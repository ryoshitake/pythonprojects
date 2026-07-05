import pandas as pd
import random
from faker import Faker

# Configuração inicial
fake = Faker('pt_BR') 
qtd_registros = 168

# Dicionário de Cidades e UFs reais para garantir consistência
# Estrutura: 'UF': ['Cidade 1', 'Cidade 2', ...]
locais_reais = {
    'SP': ['São Paulo', 'Campinas', 'Santos', 'Ribeirão Preto', 'Sorocaba', 'Guarulhos'],
    'RJ': ['Rio de Janeiro', 'Niterói', 'Duque de Caxias', 'Petrópolis', 'Nova Iguaçu'],
    'MG': ['Belo Horizonte', 'Uberlândia', 'Contagem', 'Juiz de Fora', 'Betim'],
    'RS': ['Porto Alegre', 'Caxias do Sul', 'Canoas', 'Pelotas', 'Santa Maria'],
    'PR': ['Curitiba', 'Londrina', 'Maringá', 'Ponta Grossa', 'Cascavel'],
    'BA': ['Salvador', 'Feira de Santana', 'Vitória da Conquista', 'Camaçari'],
    'PE': ['Recife', 'Jaboatão dos Guararapes', 'Olinda', 'Caruaru'],
    'SC': ['Florianópolis', 'Joinville', 'Blumenau', 'Chapecó'],
    'GO': ['Goiânia', 'Aparecida de Goiânia', 'Anápolis'],
    'CE': ['Fortaleza', 'Caucaia', 'Juazeiro do Norte']
}

lista_dados = []

print("Gerando dados limpos (sem títulos), aguarde...")

for i in range(1, qtd_registros + 1):
    # 1. Escolhe um estado aleatório
    uf = random.choice(list(locais_reais.keys()))
    
    # 2. Escolhe uma cidade válida para aquele estado
    cidade = random.choice(locais_reais[uf])
    
    # 3. Gera ID formatado
    id_cliente = f"CLI-{i:03d}" 
    
    # 4. Gera Nome Limpo (Sem Dr., Sr., Sra.)
    # Concatenamos diretamente o primeiro nome e o sobrenome para evitar prefixos
    nome_limpo = f"{fake.first_name()} {fake.last_name()}"
    
    grupo = random.choice(['Atacado', 'Varejo'])
    
    # Adiciona à lista
    lista_dados.append({
        'ID_Cliente': id_cliente,
        'UF': uf,
        'Nome_Cliente': nome_limpo,
        'Cidade': cidade,
        'Grupo_Cliente': grupo
    })

# Cria o DataFrame
df = pd.DataFrame(lista_dados)

# Garante a ordem das colunas
df = df[['ID_Cliente', 'UF', 'Nome_Cliente', 'Cidade', 'Grupo_Cliente']]

# Exporta para Excel
nome_arquivo = 'Base_Clientes.xlsx'
df.to_excel(nome_arquivo, index=False)

print(f"--- Sucesso! ---")
print(f"Arquivo '{nome_arquivo}' gerado com nomes padronizados.")