import customtkinter as ctk
import os
import shutil
import subprocess
import sys
import threading
import uuid
import winreg
import time
from datetime import datetime

# Configuração do tema
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("dark-blue")

# Caminhos do Sistema
LOCAL_APP_DATA = os.getenv('LOCALAPPDATA', '')
MTA_FOLDER = os.path.join(LOCAL_APP_DATA, 'MTA San Andreas')
TEMP_FOLDER = os.getenv('TEMP', '')
REGISTRY_MTA_PATH = r"Software\MTA"

class LoginSpoofer77(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("Spoofer 77$ - MTA Serial Changer")
        self.geometry("460x420")
        self.resizable(False, False)
        self.overrideredirect(True)  # Remove a barra padrão do Windows
        self.configure(fg_color="#050506")

        # Centralizar na tela
        self.update_idletasks()
        x = (self.winfo_screenwidth() // 2) - (460 // 2)
        y = (self.winfo_screenheight() // 2) - (420 // 2)
        self.geometry(f"+{x}+{y}")

        # Variáveis para arrastar a janela
        self._offset_x = 0
        self._offset_y = 0

        # Card principal
        self.card = ctk.CTkFrame(
            self,
            fg_color="#0a0a0c",
            border_color="#26262b",
            border_width=1,
            corner_radius=12,
        )
        self.card.pack(fill="both", expand=True, padx=1, pady=1)

        # Barra superior (arrastável)
        header = ctk.CTkFrame(self.card, fg_color="#0f0f12", height=48, corner_radius=0)
        header.pack(fill="x", padx=2, pady=(2, 0))
        header.pack_propagate(False)
        header.bind("<Button-1>", self._start_move)
        header.bind("<B1-Motion>", self._do_move)

        # Logo / Escudo + Título
        title_box = ctk.CTkFrame(header, fg_color="transparent")
        title_box.pack(side="left", padx=16)

        shield = ctk.CTkLabel(
            title_box,
            text="🛡",
            font=ctk.CTkFont(size=18),
            text_color="#ff001a",
        )
        shield.pack(side="left", padx=(0, 8))

        title = ctk.CTkLabel(
            title_box,
            text="Spoofer 77$",
            font=ctk.CTkFont(family="Segoe UI", size=16, weight="bold"),
            text_color="#ffffff",
        )
        title.pack(side="left")

        version = ctk.CTkLabel(
            title_box,
            text="v2.0.0",
            font=ctk.CTkFont(family="Segoe UI", size=11),
            text_color="#80808a",
        )
        version.pack(side="left", padx=(8, 0), pady=(2, 0))

        # Botões Minimizar / Fechar
        btn_close = ctk.CTkButton(
            header,
            text="✕",
            width=32,
            height=28,
            fg_color="transparent",
            hover_color="#e11d2b",
            text_color="#b0b0ba",
            font=ctk.CTkFont(size=13),
            command=self.destroy,
        )
        btn_close.pack(side="right", padx=(0, 10))

        btn_min = ctk.CTkButton(
            header,
            text="—",
            width=32,
            height=28,
            fg_color="transparent",
            hover_color="#232329",
            text_color="#b0b0ba",
            font=ctk.CTkFont(size=12),
            command=self._minimize,
        )
        btn_min.pack(side="right", padx=(0, 4))

        # Linha divisória
        ctk.CTkFrame(self.card, height=1, fg_color="#1f1f24").pack(fill="x")

        # Área Principal (Sem Login)
        body = ctk.CTkFrame(self.card, fg_color="transparent")
        body.pack(fill="both", expand=True, padx=32, pady=24)

        ctk.CTkLabel(
            body,
            text="Sistema de Spoofing",
            font=ctk.CTkFont(family="Segoe UI", size=17, weight="bold"),
            text_color="#f5f5f7",
        ).pack(anchor="w")

        ctk.CTkLabel(
            body,
            text="Execute para limpar logs, trocar o serial e iniciar o MTA.",
            font=ctk.CTkFont(family="Segoe UI", size=12),
            text_color="#7e7e88",
        ).pack(anchor="w", pady=(0, 20))

        # Botão Principal
        self.btn_action = ctk.CTkButton(
            body,
            text="⚡  SPOOFAR & INICIAR",
            height=46,
            corner_radius=10,
            fg_color="#0e090a",
            hover_color="#260c10",
            border_color="#ff001a",
            border_width=2,
            text_color="#ffffff",
            font=ctk.CTkFont(family="Segoe UI", size=15, weight="bold"),
            command=self.start_spoof_process,
        )
        self.btn_action.pack(fill="x")

        # Console de Status (Log)
        self.log_frame = ctk.CTkFrame(body, fg_color="#111114", corner_radius=8, height=140)
        self.log_frame.pack(fill="both", expand=True, pady=(20, 0))
        self.log_frame.pack_propagate(False)
        
        self.log_text = ctk.CTkTextbox(
            self.log_frame,
            fg_color="#111114",
            text_color="#ffffff",
            font=ctk.CTkFont(family="Consolas", size=11),
            wrap="word",
            state="disabled"
        )
        self.log_text.pack(fill="both", expand=True, padx=10, pady=10)
        self.log_text.insert("end", "Sistema pronto. Aguardando comando...\n")

    def _start_move(self, event):
        self._offset_x = event.x
        self._offset_y = event.y

    def _do_move(self, event):
        x = self.winfo_pointerx() - self._offset_x
        y = self.winfo_pointery() - self._offset_y
        self.geometry(f"+{x}+{y}")

    def _minimize(self):
        self.overrideredirect(False)
        self.iconify()
        self.bind("<FocusIn>", lambda e: self.overrideredirect(True))

    def log(self, message):
        """Adiciona mensagem ao console de status."""
        timestamp = datetime.now().strftime("[%H:%M:%S]")
        self.log_text.configure(state="normal")
        self.log_text.insert("end", f"{timestamp} {message}\n")
        self.log_text.configure(state="disabled")
        self.log_text.see("end")
        self.update_idletasks()

    def kill_mta_processes(self):
        """Encerra processos do MTA."""
        try:
            subprocess.run(['taskkill', '/f', '/im', 'mta-sa.exe'], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            self.log("Processos do MTA encerrados.")
        except Exception as e:
            self.log(f"Aviso: {e}")

    def deep_clean_local_data(self):
        """Limpa logs, cache e configs críticos."""
        if not os.path.exists(MTA_FOLDER):
            self.log("Pasta do MTA não encontrada. Pulando limpeza.")
            return

        # 1. Limpar Logs
        logs_folder = os.path.join(MTA_FOLDER, "logs")
        if os.path.exists(logs_folder):
            try:
                files = [f for f in os.listdir(logs_folder) if os.path.isfile(os.path.join(logs_folder, f))]
                for file in files:
                    try:
                        os.remove(os.path.join(logs_folder, file))
                    except Exception:
                        pass
                self.log(f"Logs limpos ({len(files)} arquivos).")
            except Exception as e:
                self.log(f"Erro ao limpar logs: {e}")

        # 2. Limpar Cache
        cache_folder = os.path.join(MTA_FOLDER, "cache")
        if os.path.exists(cache_folder):
            try:
                shutil.rmtree(cache_folder)
                self.log("Pasta de cache removida.")
            except Exception as e:
                self.log(f"Erro ao limpar cache: {e}")

        # 3. Remover Configs Críticos
        critical_files = ["config.ini", "mta.cfg", "hardware.id", "session.dat", "mta.ini"]
        removed_count = 0
        for file in critical_files:
            file_path = os.path.join(MTA_FOLDER, file)
            if os.path.exists(file_path):
                try:
                    os.remove(file_path)
                    removed_count += 1
                except Exception:
                    pass
        if removed_count > 0:
            self.log(f"{removed_count} arquivos críticos removidos.")

    def spoof_hardware_id(self):
        """Altera o HardwareID no Registro."""
        new_guid = str(uuid.uuid4())
        try:
            try:
                key = winreg.OpenKey(winreg.HKEY_CURRENT_USER, REGISTRY_MTA_PATH, 0, winreg.KEY_SET_VALUE)
                winreg.SetValueEx(key, "HardwareID", 0, winreg.REG_SZ, new_guid)
                # Limpar servidores anteriores
                try:
                    index = 0
                    while True:
                        try:
                            value_name, value_data, value_type = winreg.EnumValue(key, index)
                            if "server" in value_name.lower() or "last" in value_name.lower():
                                winreg.DeleteValue(key, value_name)
                        except OSError:
                            break
                        index += 1
                except Exception:
                    pass
                winreg.CloseKey(key)
                self.log(f"HardwareID alterado: {new_guid[:8]}...")
                return True
            except FileNotFoundError:
                key = winreg.CreateKey(winreg.HKEY_CURRENT_USER, REGISTRY_MTA_PATH)
                winreg.SetValueEx(key, "HardwareID", 0, winreg.REG_SZ, new_guid)
                winreg.CloseKey(key)
                self.log(f"Chave de Registro criada: {new_guid[:8]}...")
                return True
        except Exception as e:
            self.log(f"Erro no Registro: {e}")
            return False

    def clean_temp_files(self):
        """Limpa arquivos temporários do MTA."""
        try:
            if not os.path.exists(TEMP_FOLDER):
                return
            temp_files = [f for f in os.listdir(TEMP_FOLDER) if 'mta' in f.lower()]
            for file in temp_files:
                try:
                    os.remove(os.path.join(TEMP_FOLDER, file))
                except Exception:
                    pass
            if temp_files:
                self.log(f"{len(temp_files)} temporários removidos.")
            else:
                self.log("Nenhum temporário relevante.")
        except Exception as e:
            self.log(f"Erro em Temp: {e}")

    def find_mta_executable(self):
        """Localiza o executável do MTA."""
        common_paths = [
            r"C:\Games\MTA San Andreas\mta-sa.exe",
            r"C:\Program Files\MTA San Andreas\mta-sa.exe",
            r"C:\Program Files (x86)\MTA San Andreas\mta-sa.exe",
            os.path.join(os.getenv('USERPROFILE', ''), 'Documents', 'MTA San Andreas', 'mta-sa.exe')
        ]
        for path in common_paths:
            if os.path.exists(path):
                return path
        return None

    def launch_mta(self):
        """Inicia o MTA."""
        mta_path = self.find_mta_executable()
        if mta_path:
            try:
                subprocess.Popen(mta_path)
                self.log("MTA:SA Iniciado com sucesso!")
            except Exception as e:
                self.log(f"Falha ao iniciar MTA: {e}")
        else:
            self.log("MTA não encontrado. Inicie manualmente.")

    def start_spoof_process(self):
        """Inicia a sequência de spoofing."""
        self.btn_action.configure(state="disabled", text="PROCESSANDO...")
        self.log_text.configure(state="normal")
        self.log_text.delete("1.0", "end") # Limpa log anterior
        self.log_text.configure(state="disabled")
        
        threading.Thread(target=self._execute_sequence, daemon=True).start()

    def _execute_sequence(self):
        """Executa os passos em background."""
        time.sleep(0.5)
        self.log("1/5 Encerrando processos...")
        self.kill_mta_processes()
        time.sleep(1.0)

        self.log("2/5 Limpando logs e cache...")
        self.deep_clean_local_data()
        time.sleep(0.5)

        self.log("3/5 Modificando Hardware ID...")
        if not self.spoof_hardware_id():
            self.log("Falha no Registro!")
            self.btn_action.configure(state="normal", text="⚡  TENTAR NOVAMENTE")
            return
        
        self.log("4/5 Limpando temporários...")
        self.clean_temp_files()
        time.sleep(0.5)

        self.log("5/5 Iniciando MTA...")
        self.launch_mta()
        
        self.log("Operação Concluída. Novo Serial Ativo.")
        self.btn_action.configure(state="normal", text="⚡  SPOOFAR & INICIAR")

if __name__ == "__main__":
    app = LoginSpoofer77()
    app.mainloop()