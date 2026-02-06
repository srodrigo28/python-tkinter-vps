import tkinter as tk
from tkinter import messagebox, ttk
import paramiko

class CloneManager:
    def __init__(self, root):
        self.root = root
        self.root.title("VPS Clone Master - Ensaio 01")
        self.root.geometry("600x400")
        
        # Configurações das VPS
        self.vps_a = "77.37.126.7"
        self.vps_b = "76.13.231.97"
        
        self.setup_ui()

    def setup_ui(self):
        # Header
        tk.Label(self.root, text="Gerenciador de Clonagem Inteligente", font=("Arial", 14, "bold")).pack(pady=10)
        
        # Frame de Status de Conexão
        conn_frame = tk.LabelFrame(self.root, text="1. Teste de Conexão", padx=10, pady=10)
        conn_frame.pack(fill="x", padx=20, pady=5)
        
        self.btn_test = tk.Button(conn_frame, text="Verificar Saúde das VPS", command=self.test_connections)
        self.btn_test.pack(side="left", padx=5)
        
        self.status_a = tk.Label(conn_frame, text="Origem: --", fg="gray")
        self.status_a.pack(side="left", padx=10)
        
        self.status_b = tk.Label(conn_frame, text="Destino: --", fg="gray")
        self.status_b.pack(side="left", padx=10)

    def check_ssh(self, ip):
        """Tenta conectar via SSH usando a chave padrão do seu PC"""
        client = paramiko.SSHClient()
        client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        try:
            # Assume que você já fez o ssh-copy-id ou tem a chave no agente
            client.connect(ip, username='root', timeout=5)
            client.close()
            return True
        except:
            return False

    def test_connections(self):
        a_ok = self.check_ssh(self.vps_a)
        b_ok = self.check_ssh(self.vps_b)
        
        self.status_a.config(text=f"Origem: {'ON' if a_ok else 'OFF'}", fg="green" if a_ok else "red")
        self.status_b.config(text=f"Destino: {'ON' if b_ok else 'OFF'}", fg="green" if b_ok else "red")
        
        if a_ok and b_ok:
            messagebox.showinfo("Sucesso", "Conexão estabelecida! Pronto para analisar volumes.")
            self.show_analysis_step()