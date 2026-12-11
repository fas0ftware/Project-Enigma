"""Project Enigma: desktop QR code generator (CustomTkinter). The logic lives in enigma_core.py."""

from tkinter import colorchooser, filedialog

import customtkinter as ctk

import enigma_core as core
import enigma_theme as theme

theme.apply(ctk)

KINDS = ("Text / URL", "Wi-Fi", "Contact", "E-mail")


class ProjectEnigma(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title(f"FA Software - Project Enigma {core.__version__}")
        self.geometry("560x780")
        self.resizable(False, False)
        self.image = None
        self.data = ""
        self.style = core.Style()

        self.theme_btn = ctk.CTkButton(self, width=92, height=28, corner_radius=999, border_width=1,
                                       fg_color="transparent", hover_color=theme.SURFACE,
                                       border_color=theme.BORDER, text_color=theme.TEXT,
                                       font=(theme.MONO, 11, "bold"), command=self.toggle_theme)
        self.theme_btn.place(relx=1.0, x=-16, y=16, anchor="ne")
        self.update_theme_label()

        ctk.CTkLabel(self, text="FA SOFTWARE", font=(theme.MONO, 11), text_color=theme.MUTED).pack(pady=(52, 0))
        ctk.CTkLabel(self, text="PROJECT ENIGMA", font=(theme.SANS, 30, "bold")).pack(pady=(0, 12))
        self.kind = ctk.CTkSegmentedButton(self, values=list(KINDS), command=self.on_kind, font=(theme.SANS, 13))
        self.kind.set(KINDS[0])
        self.paint_segments()
        self.kind.pack(pady=6)

        self.fields_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.fields_frame.pack(pady=6)
        self.inputs: dict[str, ctk.CTkEntry] = {}
        self.show_fields(KINDS[0])

        options = ctk.CTkFrame(self, fg_color="transparent")
        options.pack(pady=6)
        secondary = dict(width=110, fg_color="transparent", hover_color=theme.SURFACE, border_width=1,
                         border_color=theme.BORDER, text_color=theme.TEXT)
        self.fg_btn = ctk.CTkButton(options, text="Colour", command=lambda: self.pick("fg"), **secondary)
        self.bg_btn = ctk.CTkButton(options, text="Background", command=lambda: self.pick("bg"), **secondary)
        self.logo_btn = ctk.CTkButton(options, text="Logo…", command=self.pick_logo, **secondary)
        for b in (self.fg_btn, self.bg_btn, self.logo_btn):
            b.pack(side="left", padx=4)

        ctk.CTkButton(self, text="Generate QR", command=self.generate, width=220, height=40,
                      font=(theme.SANS, 14, "bold")).pack(pady=8)
        self.preview = ctk.CTkLabel(self, text="")
        self.preview.pack(pady=8)
        self.save_btn = ctk.CTkButton(self, text="Save as PNG / SVG…", command=self.save, width=220, height=40,
                                      font=(theme.SANS, 14, "bold"))
        self.status = ctk.CTkLabel(self, text="", corner_radius=10)
        self.status.pack(side="bottom", pady=12)
        self.set_status("Ready")

    # --- look -----------------------------------------------------------------------------
    def set_status(self, text, state="normal"):
        """normal = grey, ok = text colour with a tick, error = inverted fill, bold and '!!'."""
        if state == "error":
            self.status.configure(text=f"!! {text}", fg_color=theme.TEXT, text_color=theme.INVERSE,
                                  font=(theme.MONO, 12, "bold"), padx=10)
        elif state == "ok":
            self.status.configure(text=f"✓ {text}", fg_color="transparent", text_color=theme.TEXT,
                                  font=(theme.MONO, 12), padx=0)
        else:
            self.status.configure(text=text, fg_color="transparent", text_color=theme.MUTED,
                                  font=(theme.MONO, 12), padx=0)

    def on_kind(self, kind):
        self.paint_segments()
        self.show_fields(kind)

    def paint_segments(self):
        """The selected segment is filled with the text colour, so its label takes the inverse colour."""
        current = self.kind.get()
        for value, button in getattr(self.kind, "_buttons_dict", {}).items():
            button.configure(text_color=theme.INVERSE if value == current else theme.TEXT)

    def current_mode(self):
        return ctk.get_appearance_mode().lower()

    def update_theme_label(self):
        target = "light" if self.current_mode() == "dark" else "dark"
        self.theme_btn.configure(text=f"◐ {target.upper()}")

    def toggle_theme(self):
        target = "light" if self.current_mode() == "dark" else "dark"
        ctk.set_appearance_mode(target)
        theme.save_mode(target)
        self.update_theme_label()

    # --- form -----------------------------------------------------------------------------
    def show_fields(self, kind):
        for child in self.fields_frame.winfo_children():
            child.destroy()
        fields = {
            "Text / URL": [("data", "Link or text")],
            "Wi-Fi": [("ssid", "Network name (SSID)"), ("password", "Password")],
            "Contact": [("name", "Full name"), ("phone", "Phone"), ("email", "E-mail")],
            "E-mail": [("to", "To"), ("subject", "Subject")],
        }[kind]
        self.inputs = {}
        for key, label in fields:
            entry = ctk.CTkEntry(self.fields_frame, placeholder_text=label, width=380,
                                 show="•" if key == "password" else "")
            entry.pack(pady=4)
            self.inputs[key] = entry

    def value(self, key):
        return self.inputs[key].get().strip() if key in self.inputs else ""

    def payload(self):
        kind = self.kind.get()
        if kind == "Wi-Fi":
            return core.wifi_payload(self.value("ssid"), self.value("password"))
        if kind == "Contact":
            return core.vcard_payload(self.value("name"), self.value("phone"), self.value("email"))
        if kind == "E-mail":
            return core.email_payload(self.value("to"), self.value("subject"))
        return self.value("data")

    def pick(self, which):
        colour = colorchooser.askcolor(title="Choose a colour")[1]
        if colour:
            setattr(self.style, which, colour)
            self.set_status(f"{'Colour' if which == 'fg' else 'Background'}: {colour}")

    def pick_logo(self):
        path = filedialog.askopenfilename(filetypes=[("Images", "*.png *.jpg *.jpeg *.webp")])
        self.style.logo = path or None
        self.set_status(f"Logo: {path}" if path else "No logo")

    # --- actions --------------------------------------------------------------------------
    def generate(self):
        try:
            self.data = self.payload()
            self.image = core.make_qr(self.data, self.style)
        except (ValueError, OSError) as exc:
            self.set_status(str(exc), "error")
            return
        preview = ctk.CTkImage(light_image=self.image, dark_image=self.image, size=(300, 300))
        self.preview.configure(image=preview, text="")
        self.save_btn.pack(pady=8)
        self.set_status("QR code generated.", "ok")

    def save(self):
        if self.image is None:
            return
        path = filedialog.asksaveasfilename(defaultextension=".png", initialfile="enigma_qr.png",
                                            filetypes=[("PNG image", "*.png"), ("SVG vector", "*.svg")])
        if not path:
            return
        try:
            if path.lower().endswith(".svg"):
                if self.style.logo:
                    raise ValueError("SVG export does not include the logo; save as PNG instead")
                with open(path, "w", encoding="utf-8") as fh:
                    fh.write(core.make_svg(self.data, self.style))
            else:
                self.image.save(path)
            self.set_status(f"Saved: {path}", "ok")
        except (ValueError, OSError) as exc:
            self.set_status(f"Save error: {exc}", "error")


if __name__ == "__main__":
    ProjectEnigma().mainloop()
