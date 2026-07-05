import os
import xml.etree.ElementTree as ET
import pandas as pd

# Função para extrair dados de um arquivo XML
def parse_xml(file_path):
    # Carrega o arquivo XML
    tree = ET.parse(file_path)
    root = tree.getroot()

    # Defina o namespace
    namespaces = {'nfe': 'http://www.portalfiscal.inf.br/nfe'}

    # Extrai os dados do XML
    data = {}
    # Extraindo campos do 'ide'
    ide = root.find('.//nfe:infNFe/nfe:ide', namespaces)
    if ide is not None:
        data['cUF'] = ide.find('nfe:cUF', namespaces).text
        data['cNF'] = ide.find('nfe:cNF', namespaces).text
        data['natOp'] = ide.find('nfe:natOp', namespaces).text
        data['mod'] = ide.find('nfe:mod', namespaces).text
        data['serie'] = ide.find('nfe:serie', namespaces).text
        data['nNF'] = ide.find('nfe:nNF', namespaces).text
        data['dhEmi'] = ide.find('nfe:dhEmi', namespaces).text
        data['tpNF'] = ide.find('nfe:tpNF', namespaces).text
        data['idDest'] = ide.find('nfe:idDest', namespaces).text
    
    # Extraindo dados do 'emit'
    emit = root.find('.//nfe:emit', namespaces)
    if emit is not None:
        data['CNPJ_Emit'] = emit.find('nfe:CNPJ', namespaces).text
        data['xNome_Emit'] = emit.find('nfe:xNome', namespaces).text
        data['xFant_Emit'] = emit.find('nfe:xFant', namespaces).text
        data['xLgr_Emit'] = emit.find('.//nfe:xLgr', namespaces).text
        data['nro_Emit'] = emit.find('.//nfe:nro', namespaces).text
        data['xBairro_Emit'] = emit.find('.//nfe:xBairro', namespaces).text
    
    # Extraindo dados do 'dest'
    dest = root.find('.//nfe:dest', namespaces)
    if dest is not None:
        data['CNPJ_Dest'] = dest.find('nfe:CNPJ', namespaces).text
        data['xNome_Dest'] = dest.find('nfe:xNome', namespaces).text
    
    # Extraindo produtos e impostos
    items = []
    for det in root.findall('.//nfe:det', namespaces):
        item_data = {}
        prod = det.find('nfe:prod', namespaces)
        if prod is not None:
            item_data['cProd'] = prod.find('nfe:cProd', namespaces).text
            item_data['xProd'] = prod.find('nfe:xProd', namespaces).text
            item_data['NCM'] = prod.find('nfe:NCM', namespaces).text
            item_data['vProd'] = prod.find('nfe:vProd', namespaces).text

        imposto = det.find('nfe:imposto', namespaces)
        if imposto is not None:
            item_data['vTotTrib'] = imposto.find('nfe:vTotTrib', namespaces).text

        items.append(item_data)
    
    return data, items

# Função para processar todos os arquivos XML em um diretório
def process_directory(directory):
    all_data = []
    all_items = []

    for file_name in os.listdir(directory):
        if file_name.endswith('.xml'):
            file_path = os.path.join(directory, file_name)
            data, items = parse_xml(file_path)
            all_data.append(data)
            all_items.extend(items)  # Armazena dados de todos os itens

    return all_data, all_items

# Função para salvar os dados em um arquivo Excel
def save_to_excel(all_data, all_items, output_file):
    # Cria DataFrame para os dados gerais
    df_data = pd.DataFrame(all_data)
    df_items = pd.DataFrame(all_items)

    # Cria um arquivo Excel com duas abas
    with pd.ExcelWriter(output_file, engine='openpyxl') as writer:
        df_data.to_excel(writer, sheet_name='Dados Gerais', index=False)
        df_items.to_excel(writer, sheet_name='Itens', index=False)

# Defina o diretório contendo os arquivos XML
directory = 'caminho/do/diretorio'

# Processa os arquivos XML
all_data, all_items = process_directory(directory)

# Salva os dados extraídos no arquivo Excel
output_file = 'dados_extraidos.xlsx'
save_to_excel(all_data, all_items, output_file)

print("Dados extraídos e salvos com sucesso em:", output_file)
