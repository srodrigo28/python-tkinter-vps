import os
import sys
import tkinter as tk
from tkinter import messagebox, ttk
import threading # Para não travar a interface durante o teste de conexão

# 4.1 Validar bibliotecas
try:
    import paramiko
except ImportError:
    print("ERRO: Biblioteca 'paramiko' não encontrada. Instale com: pip install paramiko")
    sys.exit(1)

class VPSCloneApp:
    def __init__(self, root):
        self.root = root
        self.root.title("VPS Clone Manager - Orquestrador")
        self.root.geometry("600x700")
        
        # Variáveis de Conexão
        self.host_a = tk.StringVar(value="77.37.126.7")
        self.user_a = tk.StringVar(value="srodrigo")
        self.pass_a = tk.StringVar()
        
        self.host_b = tk.StringVar(value="76.13.231.97")
        self.user_b = tk.StringVar(value="root")
        self.pass_b = tk.StringVar()

        self.setup_ui()

    def setup_ui(self):
        # Container Principal com Scroll (prevenção para muitos cards)
        self.main_container = ttk.Frame(self.root, padding="20")
        self.main_container.pack(fill="both", expand=True)

        # Seção VPS A
        ttk.Label(self.main_container, text="VPS ORIGEM (A)", font=("Arial", 10, "bold"), foreground="#0078d4").pack(anchor="w")
        self._create_input_pair(self.main_container, "IP:", self.host_a)
        self._create_input_pair(self.main_container, "Usuário:", self.user_a)
        self._create_input_pair(self.main_container, "Senha:", self.pass_a, show="*")

        ttk.Separator(self.main_container, orient="horizontal").pack(fill="x", pady=15)

        # Seção VPS B
        ttk.Label(self.main_container, text="VPS DESTINO (B)", font=("Arial", 10, "bold"), foreground="#d13438").pack(anchor="w")
        self._create_input_pair(self.main_container, "IP:", self.host_b)
        self._create_input_pair(self.main_container, "Usuário:", self.user_b)
        self._create_input_pair(self.main_container, "Senha:", self.pass_b, show="*")

        # Botão de Ação
        self.btn_validar = ttk.Button(self.main_container, text="1. Validar e Analisar Volumes", command=self.thread_validacao)
        self.btn_validar.pack(pady=20, fill="x")

        # Área de Log
        self.status_log = tk.Text(self.main_container, height=6, state="disabled", font=("Consolas", 9), bg="#f3f3f3")
        self.status_log.pack(fill="x", pady=5)

        # Container para os Cards (Fase 5)
        self.cards_frame = ttk.LabelFrame(self.main_container, text="Diretórios Detectados", padding="10")
        self.cards_frame.pack(fill="both", expand=True, pady=10)

    def _create_input_pair(self, parent, label, var, show=None):
        frame = ttk.Frame(parent)
        frame.pack(fill="x", pady=2)
        ttk.Label(frame, text=label, width=12).pack(side="left")
        ttk.Entry(frame, textvariable=var, show=show).pack(side="left", fill="x", expand=True)

    def log(self, mensagem):
        self.status_log.config(state="normal")
        self.status_log.insert("end", f"> {mensagem}\n")
        self.status_log.see("end")
        self.status_log.config(state="disabled")

    def testar_ssh(self, ip, user, pwd):
        client = paramiko.SSHClient()
        client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        try:
            client.connect(ip, username=user, password=pwd, timeout=8)
            client.close()
            return True, "Conectado"
        except paramiko.AuthenticationException:
            return False, "Erro de Autenticação (Senha incorreta)"
        except Exception as e:
            return False, f"Falha de Rede: {str(e)}"

    def thread_validacao(self):
        # Rodar em thread para a interface não "congelar"
        t = threading.Thread(target=self.validar_tudo)
        t.start()

    def validar_tudo(self):
        self.log("Verificando credenciais...")
        ok_a, msg_a = self.testar_ssh(self.host_a.get(), self.user_a.get(), self.pass_a.get())
        ok_b, msg_b = self.testar_ssh(self.host_b.get(), self.user_b.get(), self.pass_b.get())

        if ok_a and ok_b:
            self.log("✅ Conexões OK. Iniciando análise de disco...")
            self.gerar_cards_diretorios()
        else:
            if not ok_a: self.log(f"❌ Erro A: {msg_a}")
            if not ok_b: self.log(f"❌ Erro B: {msg_b}")
            messagebox.showerror("Erro", "Falha na validação das VPS. Verifique os logs.")

    def gerar_cards_diretorios(self):
        """Fase 5: Análise e listagem de diretórios em cards"""
        # Limpar cards antigos se houver
        for widget in self.cards_frame.winfo_children():
            widget.destroy()

        # Simulação de análise (Na próxima aula faremos o comando 'du -sh' real)
        diretorios_ficticios = [
            ("/var/www/html", "1.4 GB"),
            ("/etc/nginx", "120 KB"),
            ("/home/srodrigo", "450 MB"),
            ("Banco de Dados (MySQL Dump)", "Estimando...")
        ]

        for path, size in diretorios_ficticios:
            card = ttk.Frame(self.cards_frame, relief="ridge", borderwidth=1)
            card.pack(fill="x", pady=5, padx=2)
            
            ttk.Label(card, text=path, font=("Arial", 9, "bold")).pack(side="left", padx=10, pady=5)
            ttk.Label(card, text=size, foreground="blue").pack(side="right", padx=10)
            ttk.Checkbutton(card).pack(side="right")

        self.log("📋 Cards gerados. Escolha o que sincronizar.")

if __name__ == "__main__":
    root = tk.Tk()
    app = VPSCloneApp(root)
    root.mainloop()