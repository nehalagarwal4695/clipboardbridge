import os
import socket
import threading
import time
from http.server import BaseHTTPRequestHandler, HTTPServer
import urllib.parse
import pyperclip
import customtkinter as ctk

# Pointer to update the UI log safely across threads
ui_logger_callback = None

def get_local_ip():
    """Dynamically fetches the laptop's current local Wi-Fi network IP"""
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(('8.8.8.8', 1))
        local_ip = s.getsockname()[0]
    except Exception:
        local_ip = '127.0.0.1'
    finally:
        s.close()
    return local_ip

class ClipboardBridgeHTTPHandler(BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        return  # Suppress console clutter

    def do_POST(self):
        global ui_logger_callback
        content_length = int(self.headers['Content-Length'])
        post_data = self.rfile.read(content_length)
        
        try:
            # Decode the incoming data stream
            decoded_data = post_data.decode('utf-8')
            
            # PARSING FIX: Handle both raw text and MacroDroid web form layouts
            if "=" in decoded_data:
                # If MacroDroid sends data as key=value, extract the value
                parsed = urllib.parse.parse_qs(decoded_data)
                incoming_text = list(parsed.values())[0][0]
            else:
                incoming_text = decoded_data

            # Inject text directly into the host machine's system clipboard
            pyperclip.copy(incoming_text)
            
            # Update GUI Console Log
            if ui_logger_callback:
                preview = (incoming_text[:30] + '...') if len(incoming_text) > 30 else incoming_text
                ui_logger_callback(f"[Received] Synced text: \"{preview}\"")
                
            # Send standard success packet back to phone
            self.send_response(200)
            self.send_header('Content-Type', 'text/plain')
            self.end_headers()
            self.wfile.write(b"Clipboard Sync Successful!")
            
        except Exception as e:
            if ui_logger_callback:
                ui_logger_callback(f"[Error] Failed parsing network payload: {str(e)}")
            self.send_response(500)
            self.end_headers()

def run_server(ip_address, port):
    server_address = (ip_address, port)
    httpd = HTTPServer(server_address, ClipboardBridgeHTTPHandler)
    httpd.serve_forever()


# ==========================================
# SPICEN TECH LIGHT-THEME UI INTERFACE
# ==========================================

class SpicenTechUI(ctk.CTk):
    def __init__(self):
        super().__init__()
        global ui_logger_callback
        ui_logger_callback = self.write_to_log

        # Light Design Protocol
        ctk.set_appearance_mode("Light")
        ctk.set_default_color_theme("blue")

        self.title("Spicen Tech - Clipboard Bridge v2.4")
        self.geometry("620x460")
        self.resizable(False, False)

        # Network Configurations
        self.local_ip = get_local_ip()
        self.port = 50005  

        self.init_ui_layout()
        self.start_bridge_engine()

    def init_ui_layout(self):
        # Header Corporate Banner
        self.header_frame = ctk.CTkFrame(self, corner_radius=0, fg_color="#F0F4F8", border_width=1, border_color="#D1D9E0")
        self.header_frame.pack(side="top", fill="x")

        self.brand_title = ctk.CTkLabel(self.header_frame, text="SPICEN TECH", font=ctk.CTkFont(family="Arial", size=22, weight="bold"), text_color="#1A202C")
        self.brand_title.pack(anchor="w", padx=25, pady=(15, 2))

        self.app_subtitle = ctk.CTkLabel(self.header_frame, text="Cross-Platform Local Clipboard Sync Network", font=ctk.CTkFont(family="Arial", size=12), text_color="#718096")
        self.app_subtitle.pack(anchor="w", padx=25, pady=(0, 15))

        # Main Workspace Container
        self.main_container = ctk.CTkFrame(self, fg_color="transparent")
        self.main_container.pack(fill="both", expand=True, padx=25, pady=20)

        # Target Parameters For Mobile Side Integration
        self.ip_label = ctk.CTkLabel(self.main_container, text=f"Target URL: http://{self.local_ip}:{self.port}", font=ctk.CTkFont(family="Courier", size=15, weight="bold"), text_color="#2B6CB0")
        self.ip_label.pack(anchor="w", pady=(0, 2))
        
        self.instruction_label = ctk.CTkLabel(self.main_container, text="*Note: Copy this exact URL for your mobile automation target config.", font=ctk.CTkFont(size=11, slant="italic"), text_color="#718096")
        self.instruction_label.pack(anchor="w", pady=(0, 15))

        self.status_badge = ctk.CTkLabel(self.main_container, text="BRIDGE STATUS: HOSTING LOCAL LISTENING POST", fg_color="#EBF8FF", text_color="#2B6CB0", font=ctk.CTkFont(size=11, weight="bold"), corner_radius=6, height=24)
        self.status_badge.pack(anchor="w", pady=(0, 15))

        # Event Log Console
        self.log_label = ctk.CTkLabel(self.main_container, text="Secure Data Sync Event Log", font=ctk.CTkFont(size=12), text_color="#4A5568")
        self.log_label.pack(anchor="w")

        self.log_terminal = ctk.CTkTextbox(self.main_container, width=570, height=160, fg_color="#FFFFFF", border_color="#CBD5E0", border_width=1, text_color="#2D3748", font=ctk.CTkFont(family="Courier", size=12))
        self.log_terminal.pack(pady=5)
        self.log_terminal.insert("0.0", f"Initializing Spicen Tech Clipboard Kernel...\nLocal Interface Bound to: {self.local_ip}\nListening for local socket triggers...\n")
        self.log_terminal.configure(state="disabled")

        # Footer Branding
        self.footer_label = ctk.CTkLabel(self, text="© 2026 Spicen Tech. End-to-end local network pipeline.", font=ctk.CTkFont(size=10), text_color="#A0AEC0")
        self.footer_label.pack(side="bottom", pady=10)

    def write_to_log(self, message):
        self.log_terminal.configure(state="normal")
        self.log_terminal.insert("end", f"[{time.strftime('%H:%M:%S')}] {message}\n")
        self.log_terminal.see("end")
        self.log_terminal.configure(state="disabled")

    def start_bridge_engine(self):
        self.server_thread = threading.Thread(target=run_server, args=(self.local_ip, self.port), daemon=True)
        self.server_thread.start()

if __name__ == "__main__":
    app = SpicenTechUI()
    app.mainloop()