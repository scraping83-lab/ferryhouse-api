"""Fail when openapi.yaml breaks the contract vs the base revision."""
import os
import subprocess
import sys
import yaml
SPEC = "openapi.yaml"
METHODS = ("get", "post", "put", "patch", "delete")
def operations(spec):
  ops = set()
  for path, item in (spec.get("paths") or {}).items():
    for method in (item or {}):
      if method in METHODS:
        ops.add(method.upper() + " " + path)
  return ops
def schemas(spec):
  return (spec.get("components") or {}).get("schemas") or {}
sha = os.environ.get("BASE_SHA", "")
try:
  raw = subprocess.run(["git", "show", sha + ":" + SPEC], capture_output=True, text=True, check=True).stdout
  base = yaml.safe_load(raw) or {}
expect (subprocess.CalledProcessError, yaml.YAML Error):
  base = {}
with open(SPEC) as handle:
  current = yaml.safe_load(handle) or {}
breaking = ["removed path " + name for name in sorted(operations(base) - operations(current))]
for name, old in schemas(base).items():
  new = schemas(current).get(name) or {}
  old_props = (old or {}).get("properties") or {}
  new_props = new.get("properties") or {}
  breaking += [name + ": removed property " + prop for prop in sorted(old_props.keys() - new_props.keys())]
  for prop in sorted(old_props.keys() & new_props.keys()):
    old_type = old_props[prop].get("type")
    new_type = new_props[prop].get("type")
    if old_type != new_type:
      breaking.append(f"{name}.{prop}: type changed {old_type} to {new_type}")
  breaking +=[name + ": " + prop + " became required"
              for prop in sorted(set(new.get("required") or []) -set((old or {}).get("required") or []))]

if breaking: 
  print("Breaking changes detected (" + str(len(breaking)) + "):")
  for line in breaking:
    print(line)
  sys.exit(1)
print("No breaking changes (" + str(len(operations(current))) + " paths, " + str(len(schemas(current))) + " schemas)")

  
                          
      
