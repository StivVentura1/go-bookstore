import tkinter as tk
from tkinter import filedialog, messagebox, ttk
import pandas as pd
from twilio.rest import Client
import json
import os
from datetime import datetime

class ReminderApp:
    def __init__(self, root):
        self.root = root
        self.root.title("WhatsApp Reminder App")
        self.root.geometry("600x700")

        self.config_file = os.path.join(os.path.dirname(__file__), "config.json")
        self.load_config()

        self.csv_file = ""
        self.df = None

        self.create_widgets()

    def load_config(self):
        if os.path.exists(self.config_file):
            try:
                with open(self.config_file, "r") as f:
                    self.config = json.load(f)
            except Exception:
                self.config = {}
        else:
            self.config = {}

    def save_config(self):
        self.config = {
            "account_sid": self.sid_entry.get(),
            "auth_token": self.token_entry.get(),
            "from_number": self.from_entry.get(),
            "message_template": self.template_text.get("1.0", tk.END).strip()
        }
        with open(self.config_file, "w") as f:
            json.dump(self.config, f)
        messagebox.showinfo("Config", "Configuration saved!")

    def create_widgets(self):
        # Twilio Credentials
        tk.Label(self.root, text="Twilio Account SID:").pack(pady=(10, 0))
        self.sid_entry = tk.Entry(self.root, width=50)
        self.sid_entry.insert(0, self.config.get("account_sid", ""))
        self.sid_entry.pack()

        tk.Label(self.root, text="Twilio Auth Token:").pack(pady=(10, 0))
        self.token_entry = tk.Entry(self.root, width=50, show="*")
        self.token_entry.insert(0, self.config.get("auth_token", ""))
        self.token_entry.pack()

        tk.Label(self.root, text="Twilio WhatsApp Number (e.g., whatsapp:+14155238886):").pack(pady=(10, 0))
        self.from_entry = tk.Entry(self.root, width=50)
        self.from_entry.insert(0, self.config.get("from_number", ""))
        self.from_entry.pack()

        tk.Button(self.root, text="Save Config", command=self.save_config).pack(pady=5)

        ttk.Separator(self.root, orient='horizontal').pack(fill='x', pady=10)

        # CSV Selection
        tk.Button(self.root, text="Select CSV File", command=self.select_file).pack(pady=5)
        self.file_label = tk.Label(self.root, text="No file selected", fg="blue")
        self.file_label.pack()

        # Message Template
        tk.Label(self.root, text="Message Template (use {name}, {lastname}, {date}, etc.):").pack(pady=(10, 0))
        self.template_text = tk.Text(self.root, height=5, width=60)
        default_template = self.config.get("message_template", "Hello {name}, this is a reminder for your appointment on {date}.")
        self.template_text.insert("1.0", default_template)
        self.template_text.pack()

        # Date Filter
        tk.Label(self.root, text="Filter by Date (YYYY-MM-DD):").pack(pady=(10, 0))
        self.date_entry = tk.Entry(self.root, width=20)
        self.date_entry.insert(0, datetime.now().strftime("%Y-%m-%d"))
        self.date_entry.pack()

        # Send Button
        tk.Button(self.root, text="Send Reminders", command=self.send_reminders, bg="green", fg="white", font=("Arial", 12, "bold")).pack(pady=20)

        # Status
        self.status_label = tk.Label(self.root, text="", fg="black")
        self.status_label.pack()

    def select_file(self):
        self.csv_file = filedialog.askopenfilename(filetypes=[("CSV files", "*.csv")])
        if self.csv_file:
            self.file_label.config(text=os.path.basename(self.csv_file))
            try:
                self.df = pd.read_csv(self.csv_file)
                required_cols = ['name', 'number', 'date']
                missing = [col for col in required_cols if col not in self.df.columns]
                if missing:
                    messagebox.showerror("Error", f"CSV is missing required columns: {', '.join(missing)}")
                    self.df = None
                    self.file_label.config(text="Invalid CSV structure", fg="red")
                else:
                    messagebox.showinfo("Success", f"Loaded {len(self.df)} rows.")
                    self.file_label.config(text=os.path.basename(self.csv_file), fg="blue")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to load CSV: {e}")
                self.df = None

    def send_reminders(self):
        if self.df is None:
            messagebox.showwarning("Warning", "Please select a CSV file first.")
            return

        sid = self.sid_entry.get()
        token = self.token_entry.get()
        from_num = self.from_entry.get()
        template = self.template_text.get("1.0", tk.END).strip()
        filter_date = self.date_entry.get().strip()

        if not sid or not token or not from_num:
            messagebox.showwarning("Warning", "Please fill in all Twilio credentials.")
            return

        try:
            client = Client(sid, token)

            # Filter data
            filtered_df = self.df[self.df['date'].astype(str) == filter_date]

            if filtered_df.empty:
                messagebox.showinfo("Info", f"No records found for date {filter_date}")
                return

            count = 0
            errors = []
            for _, row in filtered_df.iterrows():
                try:
                    body = template.format(**row.to_dict())
                    to_num = str(row['number']).strip()
                    if not to_num.startswith("whatsapp:"):
                        to_num = f"whatsapp:{to_num}"

                    client.messages.create(
                        body=body,
                        from_=from_num,
                        to=to_num
                    )
                    count += 1
                except Exception as e:
                    errors.append(f"Error sending to {row.get('name', 'Unknown')}: {e}")

            if errors:
                error_msg = "\n".join(errors[:5]) # Show first 5 errors
                if len(errors) > 5:
                    error_msg += f"\n... and {len(errors)-5} more."
                messagebox.showwarning("Finished with errors", f"Sent {count} messages.\n\nErrors:\n{error_msg}")
            else:
                messagebox.showinfo("Finished", f"Successfully sent {count} reminders.")
            self.status_label.config(text=f"Sent {count} reminders.")

        except Exception as e:
            messagebox.showerror("Error", f"An error occurred: {e}")

if __name__ == "__main__":
    root = tk.Tk()
    app = ReminderApp(root)
    root.mainloop()
