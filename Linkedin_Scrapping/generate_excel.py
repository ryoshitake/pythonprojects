import pandas as pd
import os

data = [
  {
    "Curso": "Customer Experience Management",
    "Instituição": "FIAP",
    "Data Emissão": "dez de 2025",
    "Código da Certificação": "ad4b1205bcfaea2e6edcafd6e31f93ac"
  },
  {
    "Curso": "SQL Para Análise de Dados",
    "Instituição": "Infinity Big Data",
    "Data Emissão": "dez de 2025",
    "Código da Certificação": "f9e3fb62b2e040a86a2f4d2c0fedbd3bf8e85669"
  },
  {
    "Curso": "Analista de Dados na Prática - Formação Analista de Dados I",
    "Instituição": "Udemy",
    "Data Emissão": "out de 2025",
    "Código da Certificação": "UC-003fa58e-e6a9-405e-a87b-340f97aa44f5"
  },
  {
    "Curso": "Big Data & Analytics",
    "Instituição": "FIAP",
    "Data Emissão": "out de 2025",
    "Código da Certificação": "5294c4e6498258104cd137b2667a7106"
  },
  {
    "Curso": "Business Intelligence",
    "Instituição": "FIAP",
    "Data Emissão": "out de 2025",
    "Código da Certificação": "da2c861c4d59340ee49eab9c7ea79285"
  },
  {
    "Curso": "Design Thinking - Processo",
    "Instituição": "FIAP",
    "Data Emissão": "out de 2025",
    "Código da Certificação": "307daf31f4ab5702fa10c141d406122c"
  },
  {
    "Curso": "Inteligência Artificial e Computacional",
    "Instituição": "FIAP",
    "Data Emissão": "out de 2025",
    "Código da Certificação": "d3a2b02a97dccae3411bb663fb5282c5"
  },
  {
    "Curso": "Liderança com Inteligência Emocional",
    "Instituição": "LinkedIn",
    "Data Emissão": "ago de 2025",
    "Código da Certificação": None
  },
  {
    "Curso": "Kanban e Ferramentas Ágeis de Gestão de Projetos",
    "Instituição": "Fundação Getulio Vargas",
    "Data Emissão": "jun de 2025",
    "Código da Certificação": "14224579.35615.OCWKANFAEAD_00­1"
  },
  {
    "Curso": "Metodologias Ágeis de A a Z Completo",
    "Instituição": "Udemy",
    "Data Emissão": "mai de 2025",
    "Código da Certificação": "UC-49daa9fb-5d5f-4082-b0d5-02ed3341185a"
  },
  {
    "Curso": "Gerenciamento de Projetos na Prática",
    "Instituição": "Grupo Voitto",
    "Data Emissão": "fev de 2025",
    "Código da Certificação": "529073811"
  },
  {
    "Curso": "Estruturação de um Sistema de Gestão para Resultados",
    "Instituição": "Grupo Voitto",
    "Data Emissão": None,
    "Código da Certificação": None
  },
  {
    "Curso": "Formação Lean Six Sigma Black Belt",
    "Instituição": "Grupo Voitto",
    "Data Emissão": "jan de 2025",
    "Código da Certificação": "325273811"
  },
  {
    "Curso": "Pesquisa de Mercado",
    "Instituição": "Fundação Getulio Vargas",
    "Data Emissão": "jan de 2025",
    "Código da Certificação": "13927775.21671.OCWPSMEAD_00­1"
  },
  {
    "Curso": "Dataviz & Storytelling",
    "Instituição": "Cubo Três",
    "Data Emissão": "set de 2024",
    "Código da Certificação": "ZKiZlMsymU"
  },
  {
    "Curso": "ETL & Power Query",
    "Instituição": "Cubo Três",
    "Data Emissão": "set de 2024",
    "Código da Certificação": "6YGfpTTftu"
  },
  {
    "Curso": "Linguagem DAX",
    "Instituição": "Cubo Três",
    "Data Emissão": "set de 2024",
    "Código da Certificação": "z154iYazqv"
  },
  {
    "Curso": "Gestão para Resultados",
    "Instituição": "Grupo Voitto",
    "Data Emissão": "jan de 2020",
    "Código da Certificação": "148773811"
  },
  {
    "Curso": "Excel 2019: Fórmulas e Funções Avançadas",
    "Instituição": "LinkedIn",
    "Data Emissão": "dez de 2019",
    "Código da Certificação": None
  },
  {
    "Curso": "Excel 2019: Gestão e Análise de Dados",
    "Instituição": "LinkedIn",
    "Data Emissão": "dez de 2019",
    "Código da Certificação": None
  },
  {
    "Curso": "Liderança com Inteligência Emocional",
    "Instituição": "LinkedIn",
    "Data Emissão": "dez de 2019",
    "Código da Certificação": None
  },
  {
    "Curso": "Seis Sigma: Green Belt",
    "Instituição": "LinkedIn",
    "Data Emissão": None,
    "Código da Certificação": None
  }
]

df = pd.DataFrame(data)

# Ensure the directory exists
output_dir = r"g:/Meu Drive/01_Portfólio_Rogério_Hatsuo_Yoshitake/03_Projetos/00_Projetos_Pessoais/Python_Projects/Linkedin_Scrapping"
os.makedirs(output_dir, exist_ok=True)

output_file = os.path.join(output_dir, "certificacoes_linkedin.xlsx")
df.to_excel(output_file, index=False)

print(f"Arquivo criado com sucesso em: {output_file}")
