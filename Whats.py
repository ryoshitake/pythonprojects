# Passo 1: Instalação (Execute isso uma única vez no terminal ou célula separada)
# !pip install selenium webdriver-manager

# Passo 2: Importações
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
import time

# Passo 3: Configuração do Serviço (Gerenciamento automático do driver)
# O ChromeDriverManager baixa a versão correta do driver para o seu navegador atual
servico = Service(ChromeDriverManager().install())

# Passo 4: Inicialização do Navegador
nav = webdriver.Chrome(service=servico)

# Teste simples para validar
nav.get("https://web.whatsapp.com/")

# Aguarda 100 segundos para escanear o QR code manualmente'
time.sleep(100)

#mensagem = """Fala galera, tudo bem?
#Gostaria que vocês entrassem em contato comigo!
#"""


#Lista_Contato = ["#MyThings"]

#Enviar a mensagem para o meu número para depois encaminhar






