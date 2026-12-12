from pathlib import Path
from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.textinput import TextInput
from kivy.uix.button import Button

class SaemTechMobile(App):
    def build(self):
        root = BoxLayout(orientation="vertical", padding=18, spacing=10)
        root.add_widget(Label(text="SAEM TECH MOBILE", font_size="24sp"))
        root.add_widget(Label(text="Workshop repair-note companion"))
        self.customer = TextInput(hint_text="Customer name", multiline=False)
        self.phone = TextInput(hint_text="Customer phone", multiline=False)
        self.model = TextInput(hint_text="Phone brand and model", multiline=False)
        self.issue = TextInput(hint_text="Reported problem")
        for widget in (self.customer, self.phone, self.model, self.issue):
            root.add_widget(widget)
        self.status = Label(text="Notes are saved locally on this phone.")
        save = Button(text="Save repair note", size_hint_y=None, height="48dp")
        save.bind(on_press=self.save_note)
        root.add_widget(save)
        root.add_widget(self.status)
        root.add_widget(Label(text="This companion does not perform firmware flashing or security bypass."))
        return root

    def save_note(self, *_):
        if not self.customer.text.strip():
            self.status.text = "Enter the customer name."
            return
        path = Path(self.user_data_dir) / "repair_notes.txt"
        with path.open("a", encoding="utf-8") as handle:
            handle.write(f"{self.customer.text} | {self.phone.text} | {self.model.text} | {self.issue.text}\\n")
        self.status.text = "Repair note saved on this device."

if __name__ == "__main__":
    SaemTechMobile().run()
