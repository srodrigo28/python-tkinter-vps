import os
import sys
import json
import threading
import time
from tkinter import messagebox
import customtkinter as ctk

# --- 1. BIBLIOTECAS E SEGURANÇA ---
try:
    import paramiko
    from cryptography.fernet import Fernet
except ImportError:
    print("ERRO CRÍTICO: Instale as dependências!")
    print("pip install customtkinter paramiko cryptography")
    sys.exit(1)

def obter_chave():
    if not os.path.exists("secret.key"):
        key = Fernet.generate_key()
        with open("secret.key", "wb") as key_file:
            key_file.write(key)
    return open("secret.key", "rb").read()

cipher_suite = Fernet(obter_chave())

# --- 2. APLICAÇÃO ---
class VPSClonePro:
    def __init__(self, root):
        self.root = root
        self.root.title("VPS Clone Manager - Painel de Controle")
        self.root.geometry("900x800")
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")

        self.config_file = "vps_config.json"
        
        # Variáveis de Dados
        self.host_a = ctk.StringVar()
        self.user_a = ctk.StringVar(value="root")
        self.pass_a = ctk.StringVar()
        
        self.host_b = ctk.StringVar()
        self.user_b = ctk.StringVar(value="root")
        self.pass_b = ctk.StringVar()

        self.conexao_a_ok = False
        self.conexao_b_ok = False
        self.selecao_pastas = {}

        self.load_config()
        self.setup_ui()

    # --- PERSISTÊNCIA ---
    def load_config(self):
        if os.path.exists(self.config_file):
            try:
                with open(self.config_file, "r") as f:
                    dados = json.load(f)
                    self.host_a.set(dados.get("host_a", ""))
                    self.user_a.set(dados.get("user_a", ""))
                    self.host_b.set(dados.get("host_b", ""))
                    self.user_b.set(dados.get("user_b", ""))
                    
                    if dados.get("pass_a"):
                        self.pass_a.set(cipher_suite.decrypt(dados["pass_a"].encode()).decode())
                    if dados.get("pass_b"):
                        self.pass_b.set(cipher_suite.decrypt(dados["pass_b"].encode()).decode())
            except Exception:
                pass

    def save_config(self):
        try:
            dados = {
                "host_a": self.host_a.get(),
                "user_a": self.user_a.get(),
                "pass_a": cipher_suite.encrypt(self.pass_a.get().encode()).decode(),
                "host_b": self.host_b.get(),
                "user_b": self.user_b.get(),
                "pass_b": cipher_suite.encrypt(self.pass_b.get().encode()).decode()
            }
            with open(self.config_file, "w") as f:
                json.dump(dados, f)
            messagebox.showinfo("Salvo", "Credenciais atualizadas com sucesso!")
        except Exception as e:
            messagebox.showerror("Erro", f"Erro ao salvar: {e}")

    # --- INTERFACE ---
    def setup_ui(self):
        self.root.grid_columnconfigure((0, 1), weight=1)
        self.root.grid_rowconfigure(2, weight=1)

        # Cabeçalho
        ctk.CTkLabel(self.root, text="Sincronizador de VPS (A -> B)", font=("Roboto", 22, "bold")).grid(row=0, column=0, columnspan=2, pady=20)

        # === COLUNA ESQUERDA: VPS ORIGEM (A) ===
        self.frame_a = ctk.CTkFrame(self.root)
        self.frame_a.grid(row=1, column=0, padx=10, pady=10, sticky="nsew")
        
        ctk.CTkLabel(self.frame_a, text="VPS ORIGEM (A)", font=("Arial", 14, "bold"), text_color="#4ea8de").pack(pady=10)
        
        self.criar_campo(self.frame_a, "Endereço IP:", self.host_a)
        self.criar_campo(self.frame_a, "Usuário SSH:", self.user_a)
        self.criar_campo(self.frame_a, "Senha:", self.pass_a, is_pass=True)

        self.btn_test_a = ctk.CTkButton(self.frame_a, text="Testar Conexão A", fg_color="#333", border_width=1, command=lambda: self.thread_teste('A'))
        self.btn_test_a.pack(pady=15, padx=20, fill="x")
        
        self.lbl_status_a = ctk.CTkLabel(self.frame_a, text="Status: Não verificado", text_color="gray")
        self.lbl_status_a.pack(pady=5)

        # === COLUNA DIREITA: VPS DESTINO (B) ===
        self.frame_b = ctk.CTkFrame(self.root)
        self.frame_b.grid(row=1, column=1, padx=10, pady=10, sticky="nsew")
        
        ctk.CTkLabel(self.frame_b, text="VPS DESTINO (B)", font=("Arial", 14, "bold"), text_color="#ff6b6b").pack(pady=10)
        
        self.criar_campo(self.frame_b, "Endereço IP:", self.host_b)
        self.criar_campo(self.frame_b, "Usuário SSH:", self.user_b)
        self.criar_campo(self.frame_b, "Senha:", self.pass_b, is_pass=True)

        self.btn_test_b = ctk.CTkButton(self.frame_b, text="Testar Conexão B", fg_color="#333", border_width=1, command=lambda: self.thread_teste('B'))
        self.btn_test_b.pack(pady=15, padx=20, fill="x")

        self.lbl_status_b = ctk.CTkLabel(self.frame_b, text="Status: Não verificado", text_color="gray")
        self.lbl_status_b.pack(pady=5)

        # === RODAPÉ: AÇÕES GERAIS ===
        self.frame_acoes = ctk.CTkFrame(self.root, height=50)
        self.frame_acoes.grid(row=3, column=0, columnspan=2, padx=10, pady=10, sticky="ew")

        self.btn_salvar = ctk.CTkButton(self.frame_acoes, text="💾 Salvar Configurações", command=self.save_config)
        self.btn_salvar.pack(side="left", padx=20, pady=10)

        self.btn_proximo = ctk.CTkButton(self.frame_acoes, text="Avançar para Análise ➡️", state="disabled", command=self.abrir_tela_analise)
        self.btn_proximo.pack(side="right", padx=20, pady=10)

    def criar_campo(self, parent, label_text, variable, is_pass=False):
        f = ctk.CTkFrame(parent, fg_color="transparent")
        f.pack(fill="x", padx=15, pady=2)
        ctk.CTkLabel(f, text=label_text, font=("Arial", 11, "bold"), anchor="w").pack(fill="x")
        ctk.CTkEntry(f, textvariable=variable, show="*" if is_pass else None).pack(fill="x", pady=(0, 5))

    # --- LÓGICA DE TESTE INDIVIDUAL ---
    def thread_teste(self, alvo):
        threading.Thread(target=self.executar_teste_ssh, args=(alvo,), daemon=True).start()

    def executar_teste_ssh(self, alvo):
        # Define quem estamos testando
        if alvo == 'A':
            ip, user, pwd = self.host_a.get(), self.user_a.get(), self.pass_a.get()
            btn, lbl = self.btn_test_a, self.lbl_status_a
        else:
            ip, user, pwd = self.host_b.get(), self.user_b.get(), self.pass_b.get()
            btn, lbl = self.btn_test_b, self.lbl_status_b

        # UI Feedback
        btn.configure(state="disabled", text="Conectando...")
        lbl.configure(text="Tentando handshake SSH...", text_color="white")

        client = paramiko.SSHClient()
        client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        
        try:
            client.connect(ip, username=user, password=pwd, timeout=5)
            client.close()
            
            # Sucesso
            lbl.configure(text="✅ Conexão Estabelecida!", text_color="#00fa9a") # Verde Spring
            if alvo == 'A': self.conexao_a_ok = True
            else: self.conexao_b_ok = True
            
        except paramiko.AuthenticationException:
            lbl.configure(text="❌ Erro: Senha Incorreta", text_color="#ff4d4d")
            if alvo == 'A': self.conexao_a_ok = False
            else: self.conexao_b_ok = False
            
        except Exception as e:
            lbl.configure(text=f"❌ Erro de Rede: {str(e)[:30]}...", text_color="#ff4d4d")
            if alvo == 'A': self.conexao_a_ok = False
            else: self.conexao_b_ok = False
        
        finally:
            btn.configure(state="normal", text=f"Retestar Conexão {alvo}")
            self.verificar_liberacao_botao_proximo()

    def verificar_liberacao_botao_proximo(self):
        if self.conexao_a_ok and self.conexao_b_ok:
            self.btn_proximo.configure(state="normal", fg_color="green", text="Avançar para Análise ➡️")
        else:
            self.btn_proximo.configure(state="disabled", fg_color="#3b8ed0")

    def abrir_tela_analise(self):
        messagebox.showinfo("Próxima Fase", "Aqui abriria a tela de Cards de Volume (Implementar na Fase 5)")
        # A lógica dos cards entra aqui na próxima iteração

if __name__ == "__main__":
    app = ctk.CTk()
    gui = VPSClonePro(app)
    app.mainloop()