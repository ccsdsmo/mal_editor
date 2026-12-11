#! /usr/bin/env python3


APP_NAME = "mal_editor"

def write_tables(data, output_path):
    from jinja2 import Environment, PackageLoader, select_autoescape
    env = Environment(
        loader=PackageLoader(APP_NAME),
        autoescape=select_autoescape()
    )
    
    template = env.get_template("main.html.j2")

    with open(output_path, 'w') as f:
        f.write(template.render(area=data['area'], datatypes=data['datatypes']))
    print("Wrote tables in:", output_path)

def write_xml(data, output_path):
    import xml.etree.ElementTree as ET
    def _split_area_type(typename, area):
        name = typename.split('::')[-1]
        out = {}
        if name.startswith('List<'):
            # typename = List<type>
            out['name'] = name[5:-1]
            out['list'] = "true"
        else: 
            out['name'] = name

        if out['name'] in ['Composite', 'Enumeration', 'Element']:
            out['area'] = 'MAL'
        elif '::' not in typename:
            out['area'] = area
        else:
            out['area'] = typename.split('::')[0]
        return out

    # Create the root element
    root = ET.Element('mal:specification',
                             {'xmlns:mal': "http://www.ccsds.org/schema/ServiceSchema-v003",
                              'xmlns:xsi': "http://www.w3.org/2001/XMLSchema-instance",
                              })
    area = ET.SubElement(root, 'mal:area', {'name': data['area'],
                                            'number': str(data['number']),
                                            'version': str(data['version'])
                                            })
    datatypes = ET.SubElement(area, 'mal:dataTypes')
    for d in data['datatypes']:
        if d['extends'].split('::')[-1] not in ('Enumeration', 'Element', 'Attribute'):
            datatype_node = ET.SubElement(datatypes, 'mal:composite',
                                                     {'name': d['name'],
                                                     'shortFormPart': str(d['sfp']),
                                                     'comment': d.get('comment', '')})
            extends_node = ET.SubElement(datatype_node, 'mal:extends')
            parent_type = _split_area_type(d['extends'], data['area'])
            ET.SubElement(extends_node, 'mal:extends', parent_type)
            for f in d['fields']:
                if f['nullable']:
                    canBeNull = "true"
                else:
                    canBeNull = "false"
                field = { 'name': f['name'],
                          'canBeNull': canBeNull,
                          'comment': f.get('comment', '') }
                field_node = ET.SubElement(datatype_node, 'mal:field', field)
                typedata = _split_area_type(f['type'], data['area'])
                ET.SubElement(field_node, 'mal:type', typedata)

    tree = ET.ElementTree(root)
    ET.indent(tree)
    tree.write(output_path)
    print("Wrote XML in:", output_path)


if __name__ == '__main__':
    import argparse
    import os.path
    import yaml

    parser = argparse.ArgumentParser(
                    prog=APP_NAME,
                    description='Create MAL datatypes in a simple way, get the tables and XMLs')
    
    parser.add_argument('INPUT', help="MAL definition input file")
    args = parser.parse_args()
    
    with open(args.INPUT) as f:
        data = yaml.safe_load(f)
    data = data['spec']
    output_name, _ = os.path.splitext(os.path.basename(args.INPUT))
    
    write_tables(data, f'output/{output_name}.html')
    write_xml(data, f'output/{output_name}.xml')