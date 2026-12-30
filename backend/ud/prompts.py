"""Non-executable local prompt templates. Substitution exposes only named text values."""
from string import Template
from .content import read

def definitions():
    return read("prompts")

def render(key, **values):
    template=definitions()[key]
    if not isinstance(template,str):raise ValueError(f"Expected prompt text: {key}")
    return substitute(template, **values)

def substitute(template, **values):
    if not isinstance(template,str):raise ValueError("Expected text template")
    # Use string.Template, not format/eval; no attribute/index lookup or execution.
    values={k:str(v if v is not None else "") for k,v in values.items()}
    text=Template(template).substitute(values)
    if len(text)>16000:raise ValueError("Rendered prompt exceeds safety limit")
    return text

def catalog_value(key,default=None):
    catalog=definitions()["catalog"]
    return catalog[key] if default is None else catalog.get(key,default)
def catalog_text(key, **values):
    return substitute(catalog_value(key),**values)
