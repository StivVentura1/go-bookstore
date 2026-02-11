import unittest
from unittest.mock import MagicMock, patch
import pandas as pd
import os
import sys
import tkinter as tk

# Add the directory to path so we can import app
sys.path.append(os.path.dirname(__file__))
from app import ReminderApp

class TestReminderLogic(unittest.TestCase):
    def setUp(self):
        self.root = tk.Tk()
        # Mocking the initialization to avoid UI rendering and config loading
        with patch('app.ReminderApp.load_config'), patch('app.ReminderApp.create_widgets'):
            self.app = ReminderApp(self.root)
            self.app.sid_entry = MagicMock()
            self.app.token_entry = MagicMock()
            self.app.from_entry = MagicMock()
            self.app.template_text = MagicMock()
            self.app.date_entry = MagicMock()
            self.app.status_label = MagicMock()

    def tearDown(self):
        self.root.destroy()

    @patch('app.Client')
    @patch('app.messagebox')
    def test_send_reminders_logic(self, mock_messagebox, mock_twilio_client):
        # Setup mock data
        data = {
            'name': ['John', 'Jane'],
            'lastname': ['Doe', 'Smith'],
            'number': ['+1234567890', '0987654321'],
            'date': ['2025-05-20', '2025-05-21']
        }
        self.app.df = pd.DataFrame(data)

        # Setup mock inputs
        self.app.sid_entry.get.return_value = "AC123"
        self.app.token_entry.get.return_value = "token123"
        self.app.from_entry.get.return_value = "whatsapp:+111222333"
        self.app.template_text.get.return_value = "Hello {name} {lastname}, date {date}"
        self.app.date_entry.get.return_value = "2025-05-20"

        # Call the method
        self.app.send_reminders()

        # Verify Twilio client was created
        mock_twilio_client.assert_called_once_with("AC123", "token123")

        # Verify one message was sent (for John, date 2025-05-20)
        client_instance = mock_twilio_client.return_value
        client_instance.messages.create.assert_called_once_with(
            body="Hello John Doe, date 2025-05-20",
            from_="whatsapp:+111222333",
            to="whatsapp:+1234567890"
        )

        # Verify messagebox success
        mock_messagebox.showinfo.assert_any_call("Finished", "Successfully sent 1 reminders.")

if __name__ == '__main__':
    unittest.main()
