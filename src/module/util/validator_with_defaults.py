
import jsonschema

# complete with defaults present the schema object
def apply_defaults(schema, data):
    for prop, subschema in schema.get('properties', {}).items():
        if 'default' in subschema and prop not in data:
            data[prop] = subschema['default']
        elif isinstance(data.get(prop), dict):
            apply_defaults(subschema, data[prop])

# validate and apply defaults if missing in the payload, will crash if schema is not respected
def validate(schema_object, data):
    jsonschema.validate(instance=data, schema=schema_object)
    apply_defaults(schema_object, data)
