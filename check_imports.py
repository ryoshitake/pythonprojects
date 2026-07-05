try:
    import selenium
    import webdriver_manager
    print("Sucesso: Bibliotecas importadas corretamente.")
    print(f"Selenium version: {selenium.__version__}")
except ImportError as e:
    print(f"Erro: {e}")
