import os
import sys
import tkinter as tk
from tkinter import messagebox, ttk
import threading
import subprocess
import re

try:
    import paramiko
except ImportError:
    print("ERRO: pip install paramiko")
    sys.exit(1)

class VPSCloneApp:
    def __init__(self, root):
        self.root = root
        self.root.title("VPS Clone Manager - Controle de Fluxo")
        self.root.geometry("700x800")
        
        # Dados das VPS
        self.host_a = tk.StringVar(value="77.37.126.7")
        self.user_a = tk.StringVar(value="srodrigo")
        self.pass_a = tk.StringVar()
        
        self.host_b = tk.StringVar(value="76.13.231.97")
        self.user_b = tk.StringVar(value="root")
        self.pass_b = tk.StringVar()

        # Dicionário para armazenar o estado dos checkboxes {caminho: booleano}
        self.selecao_pastas = {}
        
        self.setup_ui()

    def setup_ui(self):
        main_canvas = tk.Canvas(self.root)
        scrollbar = ttk.Scrollbar(self.root, orient="vertical", command=main_canvas.yview)
        self.scrollable_frame = ttk.Frame(main_canvas)

        self.scrollable_frame.bind(
            "<Configure>",
            lambda e: main_canvas.configure(scrollregion=main_canvas.bbox("all"))
        )

        main_canvas.create_window((0, 0), window=self.scrollable_frame, anchor="nw")
        main_canvas.configure(yscrollcommand=scrollbar.set)

        main_canvas.pack(side="left", fill="both", expand=True, padx=10)
        scrollbar.pack(side="right", fill="y")

        # --- SEÇÃO DE CONEXÃO ---
        section_conn = ttk.LabelFrame(self.scrollable_frame, text="1. Credenciais", padding=10)
        section_conn.pack(fill="x", pady=5)
        
        self._create_input_pair(section_conn, "IP Origem:", self.host_a)
        self._create_input_pair(section_conn, "Senha A:", self.pass_a, show="*")
        self._create_input_pair(section_conn, "IP Destino:", self.host_b)
        self._create_input_pair(section_conn, "Senha B:", self.pass_b, show="*")

        self.btn_analisar = ttk.Button(section_conn, text="Analisar Tamanhos e Pastas", command=self.thread_analise)
        self.btn_analisar.pack(pady=10, fill="x")

        # --- SEÇÃO DE CARDS (APROVAÇÃO) ---
        self.cards_frame = ttk.LabelFrame(self.scrollable_frame, text="2. Selecione o que Copiar (Aprovação)", padding=10)
        self.cards_frame.pack(fill="both", expand=True, pady=5)

        # --- SEÇÃO DE PROGRESSO ---
        self.progress_frame = ttk.LabelFrame(self.scrollable_frame, text="3. Monitoramento em Tempo Real", padding=10)
        self.progress_frame.pack(fill="x", pady=5)

        self.progress_var = tk.DoubleVar()
        self.progress_bar = ttk.Progressbar(self.progress_frame, variable=self.progress_var, maximum=100)
        self.progress_bar.pack(fill="x", pady=5)
        
        self.lbl_detalhes = ttk.Label(self.progress_frame, text="Aguardando início...")
        self.lbl_detalhes.pack()

        self.btn_iniciar = ttk.Button(self.progress_frame, text="INICIAR CÓPIA DOS APROVADOS", state="disabled", command=self.thread_copia)
        self.btn_iniciar.pack(pady=10, fill="x")

    def _create_input_pair(self, parent, label, var, show=None):
        f = ttk.Frame(parent)
        f.pack(fill="x", pady=2)
        ttk.Label(f, text=label, width=15).pack(side="left")
        ttk.Entry(f, textvariable=var, show=show).pack(side="left", fill="x", expand=True)

    # --- FASE 5: ANÁLISE REAL ---
    def thread_analise(self):
        threading.Thread(target=self.executar_analise_remota, daemon=True).start()

    def executar_analise_remota(self):
        # Aqui simulamos o comando SSH: du -sh /var/www/* etc.
        # Na prática usaremos: stdin, stdout, stderr = client.exec_command("du -sh /var/www /home /etc")
        self.btn_analisar.config(state="disabled")
        
        # Lista exemplo (No próximo passo faremos a leitura real do SSH)
        pastas_detectadas = [
            ("/var/www/html", "2.1 GB"),
            ("/home/srodrigo", "850 MB"),
            ("/etc/nginx", "45 KB"),
            ("BANCO_DADOS_FULL.sql", "12 GB")
        ]
        
        for widget in self.cards_frame.winfo_children(): widget.destroy()

        for path, size in pastas_detectadas:
            var = tk.BooleanVar()
            self.selecao_pastas[path] = var
            
            card = ttk.Frame(self.cards_frame, relief="groove", borderwidth=1)
            card.pack(fill="x", pady=2)
            
            ttk.Checkbutton(card, variable=var).pack(side="left", padx=5)
            ttk.Label(card, text=f"{path}", width=30).pack(side="left")
            ttk.Label(card, text=size, foreground="blue").pack(side="right", padx=10)

        self.btn_iniciar.config(state="normal")
        self.btn_analisar.config(state="normal")

    # --- FASE 6: CÓPIA E MONITORAMENTO ---
    def thread_copia(self):
        threading.Thread(target=self.processar_fila_copia, daemon=True).start()

    def processar_fila_copia(self):
        aprovados = [p for p, v in self.selecao_pastas.items() if v.get()]
        
        if not aprovados:
            messagebox.showwarning("Aviso", "Selecione ao menos um item para copiar.")
            return

        for item in aprovados:
            self.lbl_detalhes.config(text=f"Copiando: {item}...")
            self.simular_rsync_com_progresso(item)
        
        messagebox.showinfo("Fim", "Sincronização concluída!")

    def simular_rsync_com_progresso(self, nome_item):
        """
        Aqui é onde a mágica acontece. O rsync envia strings como ' 45%  1.2MB/s'
        Nós capturamos isso e jogamos na barra de progresso.
        """
        for i in range(0, 101, 5): # Simulando o output do rsync
            self.progress_var.set(i)
            self.lbl_detalhes.config(text=f"Copiando {nome_item}: {i}%")
            self.root.update_idletasks()
            os.sys.stdout.flush()
            import time
            time.sleep(0.1) # Velocidade da simulação

if __name__ == "__main__":
    root = tk.Tk()
    app = VPSCloneApp(root)
    root.mainloop()