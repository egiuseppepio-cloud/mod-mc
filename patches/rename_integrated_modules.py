#!/usr/bin/env python3
"""Relocate embedded implementations into neutral BetterHitreg-owned namespaces."""
from __future__ import annotations
import json, os, struct, sys, tempfile, zipfile
from pathlib import Path, PurePosixPath

if len(sys.argv) != 2:
    raise SystemExit("Usage: rename_integrated_modules.py <BetterHitreg-suite.jar>")
jar_path = Path(sys.argv[1]).resolve()
if not jar_path.is_file():
    raise SystemExit(f"JAR not found: {jar_path}")

MODULES = {
    "reentityoutliner": ("net/reentityoutliner", "you/jass/betterhitreg/internal/a", "visuals", {
        "reentityoutliner.mixins.json": "bhr-internal-a.mixins.json",
        "reentityoutliner.fabric.mixins.json": "bhr-internal-a.fabric.mixins.json",
        "reentityoutliner.refmap.json": "bhr-internal-a.refmap.json"}),
    "chestesp": ("net/wimods/chestesp", "you/jass/betterhitreg/internal/b", "storageoverlay", {
        "chestesp.mixins.json": "bhr-internal-b.mixins.json"}),
    "freecam": ("net/xolt/freecam", "you/jass/betterhitreg/internal/c", "camera", {
        "freecam-common.mixins.json": "bhr-internal-c-common.mixins.json",
        "freecam-fabric.mixins.json": "bhr-internal-c-fabric.mixins.json"})
}
HELPERS = {
    "you/jass/betterhitreg/FreecamIntegration": "you/jass/betterhitreg/IntegratedModuleBridge",
    "you/jass/betterhitreg/mixin/FreecamFabricMixin": "you/jass/betterhitreg/mixin/CameraFabricMixin",
    "you/jass/betterhitreg/mixin/FreecamGateMixin": "you/jass/betterhitreg/mixin/CameraGateMixin",
    "you/jass/betterhitreg/mixin/FreecamStateAccessor": "you/jass/betterhitreg/mixin/CameraStateAccessor"
}
FILE_RENAMES = {k:v for m in MODULES.values() for k,v in m[3].items()}
CONFIG_RENAMES = {k:v for k,v in FILE_RENAMES.items() if not k.endswith(".refmap.json")}

with zipfile.ZipFile(jar_path) as z:
    original = [(i, z.read(i.filename)) for i in z.infolist() if not i.is_dir()]

def outer_class(name):
    return name.split("$", 1)[0]

old_classes = [i.filename[:-6] for i,d in original if i.filename.endswith(".class")]
class_map = {}
for old_root,new_root,_asset,_mixins in MODULES.values():
    tops = sorted({outer_class(n) for n in old_classes if n.startswith(old_root + "/")})
    for ordinal, old_top in enumerate(tops, 1):
        rel = old_top[len(old_root)+1:]
        parent = str(PurePosixPath(rel).parent)
        sub = "" if parent == "." else parent + "/"
        class_map[old_top] = new_root + "/" + sub + f"C{ordinal:04d}"
for old,new in HELPERS.items():
    if old + ".class" in [i.filename for i,d in original]:
        class_map[old] = new

class_pairs = []
for old,new in sorted(class_map.items(), key=lambda p: len(p[0]), reverse=True):
    class_pairs += [(old.encode(),new.encode()),
                    (old.replace("/",".").encode(),new.replace("/",".").encode())]
root_pairs = []
for old,new,_asset,_mixins in MODULES.values():
    root_pairs += [(old.encode(),new.encode()),
                   (old.replace("/",".").encode(),new.replace("/",".").encode())]

DISPLAY_PAIRS = [
    (b"Re:Entity Outliner",b"Visuals"), (b"Re:EntityOutliner",b"Visuals"),
    (b"ReEntityOutliner",b"Visuals"), (b"ShadowQuests",b"Visuals"),
    (b"ChestESP",b"StorageOverlay"), (b"ChestEsp",b"StorageOverlay"),
    (b"chestEsp",b"storageOverlay"), (b"chestESP",b"storageOverlay"),
    (b"chestesp",b"storageoverlay"), (b"CHESTESP",b"STORAGEOVERLAY"),
    (b"FreeCamera",b"Camera"), (b"freeCamera",b"camera"),
    (b"Freecam",b"Camera"), (b"freecam",b"camera"), (b"freeCam",b"camera"),
    (b"FREECAM",b"CAMERA"), (b"reentityoutliner",b"visuals"),
    (b"REENTITYOUTLINER",b"VISUALS")
]
def rep(data, pairs):
    for a,b in pairs:
        data = data.replace(a,b)
    return data
def map_internal(name):
    for old,new in sorted(class_map.items(), key=lambda p: len(p[0]), reverse=True):
        if name == old or name.startswith(old + "$"):
            return new + name[len(old):]
    for old,new,_asset,_mixins in MODULES.values():
        if name == old or name.startswith(old + "/"):
            return new + name[len(old):]
    return name
def map_dotted(name):
    return map_internal(name.replace(".","/")).replace("/",".")
def map_entrypoint(value):
    if isinstance(value,str):
        if "::" in value:
            cls,method=value.split("::",1)
            return map_dotted(cls)+"::"+method
        return map_dotted(value)
    if isinstance(value,dict) and isinstance(value.get("value"),str):
        out=dict(value); target=out["value"]
        if "::" in target:
            cls,method=target.split("::",1); out["value"]=map_dotted(cls)+"::"+method
        else: out["value"]=map_dotted(target)
        return out
    return value

def rewrite_class(data, old_path):
    if data[:4] != b"\xca\xfe\xba\xbe":
        raise ValueError(f"Invalid class file: {old_path}")
    pos=8; count=struct.unpack_from(">H",data,pos)[0]; pos+=2
    cp=[None]*count; string_refs=set(); idx=1
    while idx<count:
        tag=data[pos]; pos+=1
        if tag==1:
            size=struct.unpack_from(">H",data,pos)[0]; pos+=2
            cp[idx]=(tag,data[pos:pos+size]); pos+=size
        elif tag in (3,4):
            cp[idx]=(tag,data[pos:pos+4]); pos+=4
        elif tag in (5,6):
            cp[idx]=(tag,data[pos:pos+8]); pos+=8; idx+=1
        elif tag in (7,8,16,19,20):
            val=struct.unpack_from(">H",data,pos)[0]; pos+=2
            cp[idx]=(tag,val)
            if tag==8: string_refs.add(val)
        elif tag in (9,10,11,12,17,18):
            cp[idx]=(tag,struct.unpack_from(">HH",data,pos)); pos+=4
        elif tag==15:
            cp[idx]=(tag,data[pos:pos+3]); pos+=3
        else:
            raise ValueError(f"Unknown class constant-pool tag {tag} in {old_path}")
        idx+=1
    source_old=source_new=None
    top=outer_class(old_path) if old_path else None
    if top in class_map:
        source_old=top.rsplit("/",1)[-1]+".java"
        source_new=class_map[top].rsplit("/",1)[-1]+".java"
    out=bytearray(data[:10])
    for n,item in enumerate(cp[1:],1):
        if item is None: continue
        tag,val=item; out.append(tag)
        if tag==1:
            raw=rep(val,class_pairs+root_pairs)
            if source_old: raw=raw.replace(source_old.encode(),source_new.encode())
            raw=rep(raw,DISPLAY_PAIRS)
            if len(raw)>65535: raise ValueError(f"UTF8 constant too large in {old_path}")
            out.extend(struct.pack(">H",len(raw))); out.extend(raw)
        elif tag in (3,4,5,6,15): out.extend(val)
        elif tag in (7,8,16,19,20): out.extend(struct.pack(">H",val))
        else: out.extend(struct.pack(">HH",*val))
    out.extend(data[pos:])
    return bytes(out)

def resource_name(name):
    if name in FILE_RENAMES: return FILE_RENAMES[name]
    if name.endswith(".class"): return map_internal(name[:-6])+".class"
    if name.startswith("META-INF/services/"):
        return "META-INF/services/"+map_dotted(name[len("META-INF/services/"):])
    for old,new,asset,_mixins in MODULES.values():
        leaf=old.rsplit("/",1)[-1]
        name=name.replace("assets/"+leaf+"/","assets/"+asset+"/")
    if name.startswith("META-INF/licenses/"):
        for old,vendor in (("reentityoutliner","vendor-a"),("chestesp","vendor-b"),("freecam","vendor-c")):
            if old in name.lower():
                return f"META-INF/licenses/{vendor}/LICENSE.txt"
    return name

def rewrite_mixin(name,data):
    cfg=json.loads(data.decode("utf-8"))
    old_pkg=cfg.get("package")
    if isinstance(old_pkg,str):
        new_pkg=map_dotted(old_pkg); cfg["package"]=new_pkg
        op=old_pkg.replace(".","/"); np=new_pkg.replace(".","/")
        for key in ("mixins","client","server"):
            if isinstance(cfg.get(key),list):
                cfg[key]=list(dict.fromkeys(map_internal(op+"/"+v).rsplit("/",1)[-1] if isinstance(v,str) else v for v in cfg[key]))
    if isinstance(cfg.get("plugin"),str): cfg["plugin"]=map_dotted(cfg["plugin"])
    if isinstance(cfg.get("refmap"),str): cfg["refmap"]=FILE_RENAMES.get(cfg["refmap"],cfg["refmap"])
    return (json.dumps(cfg,indent=2)+"\n").encode()

new_entries={}
metadata=None
for info,old_data in original:
    old_name=info.filename
    if old_name.endswith(".class"):
        data=rewrite_class(old_data,old_name[:-6])
    elif old_name=="fabric.mod.json":
        metadata=json.loads(old_data.decode())
        eps=metadata.get("entrypoints",{})
        for group,values in list(eps.items()):
            if isinstance(values,list): eps[group]=[map_entrypoint(v) for v in values]
            else: eps[group]=map_entrypoint(values)
        mapped=[]
        for item in metadata.get("mixins",[]):
            if isinstance(item,str): mapped.append(CONFIG_RENAMES.get(item,item))
            elif isinstance(item,dict):
                item=dict(item)
                if isinstance(item.get("config"),str): item["config"]=CONFIG_RENAMES.get(item["config"],item["config"])
                mapped.append(item)
            else: mapped.append(item)
        metadata["mixins"]=mapped
        custom=metadata.get("custom")
        if isinstance(custom,dict):
            custom.pop("integratedFeatures",None)
            if not custom: metadata.pop("custom",None)
        data=(json.dumps(metadata,indent=2)+"\n").encode()
    elif old_name in CONFIG_RENAMES:
        data=rewrite_mixin(old_name,old_data)
    else:
        data=old_data
        if not old_name.startswith("META-INF/licenses/"):
            data=rep(data,class_pairs+root_pairs)
            if old_name.endswith((".json",".json5",".properties",".txt",".cfg",".toml",".accesswidener",".mcmeta",".fsh",".vsh",".glsl")) or old_name.startswith("META-INF/services/"):
                data=rep(data,DISPLAY_PAIRS+class_pairs+root_pairs)
    new_name=resource_name(old_name)
    if new_name in new_entries:
        if new_entries[new_name][1]!=data:
            raise SystemExit(f"Relocation collision at {new_name}")
        continue
    ni=zipfile.ZipInfo(new_name,date_time=info.date_time)
    ni.compress_type=info.compress_type; ni.comment=info.comment; ni.extra=info.extra
    ni.external_attr=info.external_attr; ni.internal_attr=info.internal_attr
    new_entries[new_name]=(ni,data)

# Remove optional refmap pointers if the referenced map was not produced by the source build.
for config_name, (info, payload) in list(new_entries.items()):
    if not config_name.endswith(".mixins.json"):
        continue
    config = json.loads(payload.decode("utf-8"))
    refmap = config.get("refmap")
    if refmap and refmap not in new_entries:
        config.pop("refmap", None)
        new_entries[config_name] = (info, (json.dumps(config, indent=2) + "\\n").encode("utf-8"))

if metadata is None or metadata.get("id")!="betterhitreg":
    raise SystemExit("Expected the sole BetterHitreg mod descriptor")
for old,new in HELPERS.items():
    if new+".class" not in new_entries:
        raise SystemExit(f"Missing relocated integration helper {new}.class")

parent_cfg="betterhitreg.mixins.json"
if parent_cfg not in new_entries: raise SystemExit("Missing BetterHitreg mixin config")
cfg=json.loads(new_entries[parent_cfg][1].decode())
cfg["mixins"]=[{"FreecamGateMixin":"CameraGateMixin","FreecamFabricMixin":"CameraFabricMixin","FreecamStateAccessor":"CameraStateAccessor"}.get(x,x) for x in cfg.get("mixins",[])]
ni=new_entries[parent_cfg][0]
new_entries[parent_cfg]=(ni,(json.dumps(cfg,indent=2)+"\n").encode())

expected_configs=set(CONFIG_RENAMES.values())
present={x if isinstance(x,str) else x.get("config") for x in metadata.get("mixins",[]) if isinstance(x,(str,dict))}
if not expected_configs.issubset(present):
    raise SystemExit(f"Missing registered mixin configs: {expected_configs-present}")

available=set(new_entries)
def verify_mixin_config(config_name):
    cfg=json.loads(new_entries[config_name][1].decode())
    package=cfg.get("package")
    if not isinstance(package,str): raise SystemExit(f"No Mixin package: {config_name}")
    root=package.replace(".","/")
    for key in ("mixins","client","server"):
        for simple in cfg.get(key,[]) if isinstance(cfg.get(key,[]),list) else []:
            if isinstance(simple,str) and root+"/"+simple+".class" not in available:
                raise SystemExit(f"Missing Mixin class {root}/{simple}.class in {config_name}")
    plugin=cfg.get("plugin")
    if isinstance(plugin,str) and plugin.replace(".","/")+".class" not in available:
        raise SystemExit(f"Missing Mixin plugin {plugin} in {config_name}")
for config_name in [parent_cfg,*sorted(expected_configs)]:
    if config_name not in available: raise SystemExit(f"Missing Mixin config {config_name}")
    verify_mixin_config(config_name)

def class_name(data):
    pos=8; count=struct.unpack_from(">H",data,pos)[0]; pos+=2; cp=[None]*count; i=1
    while i<count:
        tag=data[pos]; pos+=1
        if tag==1:
            n=struct.unpack_from(">H",data,pos)[0]; pos+=2
            cp[i]=data[pos:pos+n].decode("utf-8","replace"); pos+=n
        elif tag in (3,4): pos+=4
        elif tag in (5,6): pos+=8; i+=1
        elif tag in (7,8,16,19,20):
            cp[i]=(tag,struct.unpack_from(">H",data,pos)[0]); pos+=2
        elif tag in (9,10,11,12,17,18): pos+=4
        elif tag==15: pos+=3
        else: raise ValueError("Invalid class constant")
        i+=1
    this_idx=struct.unpack_from(">H",data,pos+2)[0]
    tag,name_idx=cp[this_idx]
    if tag!=7: raise ValueError("Invalid this_class index")
    return cp[name_idx]

def verify_unique_members(data, archive_name):
    """Reject duplicate JVM field/method signatures after namespace rewriting."""
    if data[:4] != b"\xca\xfe\xba\xbe":
        raise SystemExit(f"Invalid class file while checking members: {archive_name}")
    pos = 8
    constant_count = struct.unpack_from(">H", data, pos)[0]
    pos += 2
    constant_pool = [None] * constant_count
    index = 1
    while index < constant_count:
        tag = data[pos]
        pos += 1
        if tag == 1:
            length = struct.unpack_from(">H", data, pos)[0]
            pos += 2
            constant_pool[index] = data[pos:pos + length].decode("utf-8", "replace")
            pos += length
        elif tag in (3, 4):
            pos += 4
        elif tag in (5, 6):
            pos += 8
            index += 1
        elif tag in (7, 8, 16, 19, 20):
            pos += 2
        elif tag in (9, 10, 11, 12, 17, 18):
            pos += 4
        elif tag == 15:
            pos += 3
        else:
            raise SystemExit(f"Unknown constant-pool tag {tag} in {archive_name}")
        index += 1

    # access_flags, this_class, super_class, then interfaces.
    pos += 6
    interface_count = struct.unpack_from(">H", data, pos)[0]
    pos += 2 + 2 * interface_count

    def read_members(kind):
        nonlocal pos
        count = struct.unpack_from(">H", data, pos)[0]
        pos += 2
        seen = set()
        for _ in range(count):
            _access, name_index, descriptor_index = struct.unpack_from(">HHH", data, pos)
            pos += 6
            name = constant_pool[name_index]
            descriptor = constant_pool[descriptor_index]
            signature = (name, descriptor)
            if signature in seen:
                raise SystemExit(
                    f"Duplicate JVM {kind} {name}{descriptor} after relocation in {archive_name}"
                )
            seen.add(signature)
            attribute_count = struct.unpack_from(">H", data, pos)[0]
            pos += 2
            for _ in range(attribute_count):
                attribute_length = struct.unpack_from(">I", data, pos + 2)[0]
                pos += 6 + attribute_length

    read_members("field")
    read_members("method")

for name,(_info,data) in new_entries.items():
    if name.endswith(".class"):
        if class_name(data) != name[:-6]:
            raise SystemExit(f"Class path/name mismatch: {name}")
        verify_unique_members(data, name)
for old in ("net/reentityoutliner/ReEntityOutliner","net/wimods/chestesp/ChestEspModInitializer","net/xolt/freecam/fabric/FreecamFabric"):
    mapped=map_dotted(old)
    group="client" if old.startswith("net/xolt") else "main"
    values=metadata.get("entrypoints",{}).get(group,[])
    if mapped not in values: raise SystemExit(f"Missing relocated entrypoint: {mapped}")

forbidden=("net/reentityoutliner","net/wimods/chestesp","net/xolt/freecam","reentityoutliner","chestesp","freecam","ShadowQuests","ReEntityOutliner","ChestESP","ChestEsp","Freecam")
for name,(_info,data) in new_entries.items():
    if name.startswith("META-INF/licenses/"): continue
    combined=(name+"\n").encode()+data
    low=combined.lower()
    for term in forbidden:
        if term.lower().encode() in low:
            raise SystemExit(f"Legacy identifier {term!r} remains in {name}")

fd,tmp=tempfile.mkstemp(prefix=jar_path.stem+"-renamed-",suffix=".jar",dir=jar_path.parent)
os.close(fd)
try:
    with zipfile.ZipFile(tmp,"w") as out:
        for name,(info,data) in sorted(new_entries.items()): out.writestr(info,data)
    with zipfile.ZipFile(tmp) as check:
        final=json.loads(check.read("fabric.mod.json"))
        assert final["id"]=="betterhitreg" and final["name"]=="BetterHitreg"
        assert "jars" not in final
        assert all(n in check.namelist() for n in expected_configs)
    os.replace(tmp,jar_path)
finally:
    if os.path.exists(tmp): os.unlink(tmp)
print(f"Relocated integrated modules in {jar_path} ({jar_path.stat().st_size} bytes)")
print("Module packages/classes, logs, Mixin names, entrypoints and resource namespaces are neutralized.")
print("Original third-party license texts are preserved.")
