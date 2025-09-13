# app_jwt_gui.py
import tkinter as tk
from tkinter import ttk, messagebox
import time
from datetime import datetime, timedelta, timezone
import jwt  # PyJWT
from jwt.exceptions import ExpiredSignatureError, InvalidSignatureError, InvalidTokenError

def create_jwt(payload: dict, secret: str, exp_seconds: int) -> str:
    now = datetime.now(timezone.utc)
    claims = {
        "iat": int(now.timestamp()),
        "nbf": int(now.timestamp()),
        "exp": int((now + timedelta(seconds=exp_seconds)).timestamp()),
        "data": payload,
    }
    return jwt.encode(claims, secret, algorithm="HS256")

def decode_for_display(token: str) -> dict:
    # Solo para mostrar (sin verificar) — NO usar en producción
    return jwt.decode(token, options={"verify_signature": False})

class JWTGuiApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Demo JWT (GUI) - Expiración y Validación")
        # ↑ más alto para que todo sea visible
        self.root.geometry("700x680")
        self.root.resizable(False, False)

        # Estado
        self.token = None
        self.exp_ts = None
        self.countdown_job = None

        # IMPORTANTE: ponemos los botones ANTES del output para que queden arriba
        self.build_form()
        self.build_actions()
        self.build_output()

    def build_form(self):
        frm = ttk.LabelFrame(self.root, text="Datos")
        frm.pack(fill="x", padx=12, pady=10)

        # Campos
        self.var_carne = tk.StringVar(value="1990-21-2784")
        self.var_nombre = tk.StringVar(value="José Alexander Sey Sirin")
        self.var_curso = tk.StringVar(value="Seguridad y Auditoría de Sistemas")
        self.var_seccion = tk.StringVar(value="A")
        self.var_secret = tk.StringVar(value="clave_correcta_UMG_2025")
        self.var_exp = tk.IntVar(value=20)  # segundos por defecto

        def add_row(parent, label, var, width=28):
            r = tk.Frame(parent)
            r.pack(fill="x", padx=8, pady=4)
            ttk.Label(r, text=label, width=18).pack(side="left")
            ttk.Entry(r, textvariable=var, width=width).pack(side="left", padx=5)

        add_row(frm, "Carnet:", self.var_carne)
        add_row(frm, "Nombre completo:", self.var_nombre, width=40)
        add_row(frm, "Curso:", self.var_curso, width=40)
        add_row(frm, "Sección:", self.var_seccion)
        add_row(frm, "Secreto (HS256):", self.var_secret, width=40)

        # Expiración
        r = tk.Frame(frm)
        r.pack(fill="x", padx=8, pady=4)
        ttk.Label(r, text="Exp. (segundos):", width=18).pack(side="left")
        ttk.Spinbox(r, from_=2, to=300, textvariable=self.var_exp, width=10).pack(side="left", padx=5)

    def build_actions(self):
        # Barra de acciones visible debajo del formulario (arriba del output)
        toolbar = ttk.Frame(self.root)
        toolbar.pack(fill="x", padx=12, pady=(0, 8))

        ttk.Button(toolbar, text="Generar Token", command=self.on_generate).pack(side="left")
        ttk.Button(toolbar, text="Probar Clave…", command=self.open_test_window).pack(side="left", padx=6)
        ttk.Button(toolbar, text="Reset", command=self.reset_all).pack(side="left", padx=6)
        ttk.Button(toolbar, text="Validar (rápido)", command=self.quick_validate).pack(side="right")

    def build_output(self):
        frm = ttk.LabelFrame(self.root, text="Token y Estado")
        frm.pack(fill="both", expand=True, padx=12, pady=10)

        # Contador
        top = tk.Frame(frm)
        top.pack(fill="x", pady=(6, 2))
        self.lbl_count = ttk.Label(top, text="⏳ Sin token", font=("Segoe UI", 11, "bold"))
        self.lbl_count.pack(side="left", padx=6)

        # Estado de validación rápida
        self.lbl_status = ttk.Label(top, text="")
        self.lbl_status.pack(side="right", padx=6)

        # Token (texto) con scrollbar horizontal
        token_frame = tk.Frame(frm)
        token_frame.pack(fill="both", expand=False, padx=8, pady=6)
        xscroll = tk.Scrollbar(token_frame, orient="horizontal")
        self.txt = tk.Text(token_frame, height=6, wrap="none", xscrollcommand=xscroll.set)
        self.txt.pack(fill="both", expand=True)
        xscroll.config(command=self.txt.xview)
        xscroll.pack(fill="x")
        self.txt.configure(state="disabled")

        # Payload mostrado (sin verificación) con scrollbar vertical
        payload_frame = tk.Frame(frm)
        payload_frame.pack(fill="both", expand=True, padx=8, pady=(0, 8))
        yscroll = tk.Scrollbar(payload_frame)
        yscroll.pack(side="right", fill="y")
        self.txt_payload = tk.Text(payload_frame, height=12, wrap="word", yscrollcommand=yscroll.set)
        self.txt_payload.pack(fill="both", expand=True)
        yscroll.config(command=self.txt_payload.yview)
        self.txt_payload.configure(state="disabled")

    def on_generate(self):
        carne = self.var_carne.get().strip()
        nombre = self.var_nombre.get().strip()
        curso = self.var_curso.get().strip()
        seccion = self.var_seccion.get().strip()
        secret = self.var_secret.get()
        exp_sec = max(2, int(self.var_exp.get() or 8))

        if not all([carne, nombre, curso, seccion]):
            messagebox.showwarning("Faltan datos", "Completa: carnet, nombre, curso y sección.")
            return

        payload = {"carne": carne, "nombre": nombre, "curso": curso, "seccion": seccion}
        try:
            self.token = create_jwt(payload, secret, exp_sec)
        except Exception as e:
            messagebox.showerror("Error al crear JWT", str(e))
            return

        # Calcular timestamp de expiración (sin verificación)
        try:
            decoded_no_verify = decode_for_display(self.token)
            self.exp_ts = int(decoded_no_verify.get("exp"))
        except Exception:
            self.exp_ts = None
            decoded_no_verify = {}

        # Mostrar token
        self._set_text(self.txt, self.token)

        # Mostrar payload sin verificación
        pretty = self._pretty_json(decoded_no_verify)
        self._set_text(self.txt_payload, pretty)

        # Iniciar contador
        self.lbl_status.configure(text="")
        self._start_countdown()

        messagebox.showinfo("Token generado", "JWT generado con expiración corta.\n¡Usa 'Probar Clave…' para validarlo!")

    def _start_countdown(self):
        self._cancel_countdown()
        self._tick()

    def _tick(self):
        if not self.exp_ts:
            self.lbl_count.configure(text="⏳ Sin token")
            return
        remaining = self.exp_ts - int(time.time())
        if remaining > 0:
            self.lbl_count.configure(text=f"⏳ Expira en: {remaining} s")
            self.countdown_job = self.root.after(250, self._tick)
        else:
            self.lbl_count.configure(text="⛔ Token EXPIRADO")
            self.lbl_status.configure(text="")

    def _cancel_countdown(self):
        if self.countdown_job:
            self.root.after_cancel(self.countdown_job)
            self.countdown_job = None

    def open_test_window(self):
        if not self.token:
            messagebox.showinfo("Sin token", "Primero genera un token.")
            return

        win = tk.Toplevel(self.root)
        win.title("Probar Clave vs Token Actual")
        win.geometry("420x220")
        win.resizable(False, False)

        tk.Label(win, text="Clave a probar:", font=("Segoe UI", 10)).pack(anchor="w", padx=12, pady=(12, 2))
        var_try = tk.StringVar()
        ent = ttk.Entry(win, textvariable=var_try, width=46, show="•")
        ent.pack(fill="x", padx=12)
        ent.focus_set()

        lbl_result = ttk.Label(win, text="—", font=("Segoe UI", 10, "bold"))
        lbl_result.pack(anchor="w", padx=12, pady=10)

        def do_validate():
            secret_try = var_try.get()
            if not secret_try:
                lbl_result.configure(text="Ingresa una clave para probar.")
                return
            try:
                decoded = jwt.decode(self.token, secret_try, algorithms=["HS256"])
                data = decoded.get("data", {})
                lbl_result.configure(text=f"✅ VÁLIDO. Carne: {data.get('carne')} | Exp OK")
            except InvalidSignatureError:
                lbl_result.configure(text="❌ Firma inválida (clave incorrecta).")
            except ExpiredSignatureError:
                lbl_result.configure(text="⏰ Token EXPIRADO.")
            except InvalidTokenError as e:
                lbl_result.configure(text=f"❌ Token inválido: {e}")

        def validate_every_second():
            if var_try.get():
                do_validate()
            if win.winfo_exists():
                win.after(1000, validate_every_second)

        btns = tk.Frame(win)
        btns.pack(fill="x", padx=12, pady=8)
        ttk.Button(btns, text="Validar ahora", command=do_validate).pack(side="left")
        ttk.Button(btns, text="Cerrar", command=win.destroy).pack(side="right")

        validate_every_second()

    def quick_validate(self):
        if not self.token:
            messagebox.showinfo("Sin token", "Primero genera un token.")
            return
        secret = self.var_secret.get()
        try:
            _ = jwt.decode(self.token, secret, algorithms=["HS256"])
            self.lbl_status.configure(text="✅ Válido (clave del formulario)")
        except InvalidSignatureError:
            self.lbl_status.configure(text="❌ Firma inválida")
        except ExpiredSignatureError:
            self.lbl_status.configure(text="⏰ Expirado")
        except InvalidTokenError as e:
            self.lbl_status.configure(text=f"❌ Inválido: {e}")

    def reset_all(self):
        self._cancel_countdown()
        self.token = None
        self.exp_ts = None
        self.lbl_count.configure(text="⏳ Sin token")
        self.lbl_status.configure(text="")
        self._set_text(self.txt, "")
        self._set_text(self.txt_payload, "")

    @staticmethod
    def _set_text(widget: tk.Text, value: str):
        widget.configure(state="normal")
        widget.delete("1.0", "end")
        widget.insert("1.0", value)
        widget.configure(state="disabled")

    @staticmethod
    def _pretty_json(obj: dict) -> str:
        try:
            import json
            return json.dumps(obj, indent=2, ensure_ascii=False)
        except Exception:
            return str(obj)

def main():
    root = tk.Tk()
    style = ttk.Style()
    try:
        style.theme_use("clam")
    except tk.TclError:
        pass

    app = JWTGuiApp(root)

    # Atajo de teclado: Enter -> Generar Token
    root.bind("<Return>", lambda e: app.on_generate())

    root.mainloop()

if __name__ == "__main__":
    main()
