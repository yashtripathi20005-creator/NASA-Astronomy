"""
NASA APOD Viewer GUI
Graphical interface for viewing Astronomy Pictures of the Day.
"""

import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
from datetime import datetime, timedelta
from PIL import Image, ImageTk
import requests
from io import BytesIO
import threading
import webbrowser

from nasa_apod import NASAAPODClient, format_explanation


class APODViewer:
    """Main GUI application for viewing APOD images."""
    
    def __init__(self, api_key: str = "DEMO_KEY"):
        """
        Initialize the APOD viewer.
        
        Args:
            api_key: NASA API key. Use "DEMO_KEY" for testing.
        """
        self.client = NASAAPODClient(api_key)
        self.current_date = datetime.now()
        self.current_image = None
        self.image_url = None
        self.is_loading = False
        
        # Create the main window
        self.root = tk.Tk()
        self.root.title("NASA Astronomy Picture of the Day")
        self.root.geometry("1000x800")
        self.root.minsize(600, 500)
        
        # Set dark theme colors
        self.bg_color = "#1a1a2e"
        self.fg_color = "#e0e0e0"
        self.accent_color = "#16213e"
        self.button_color = "#0f3460"
        self.highlight_color = "#e94560"
        
        self.root.configure(bg=self.bg_color)
        
        # Create the interface
        self.create_widgets()
        
        # Load today's APOD
        self.load_apod()
        
    def create_widgets(self):
        """Create all GUI widgets."""
        # Main container
        main_frame = tk.Frame(self.root, bg=self.bg_color)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        # Title label
        self.title_label = tk.Label(
            main_frame,
            text="Loading...",
            font=("Helvetica", 18, "bold"),
            bg=self.bg_color,
            fg=self.fg_color,
            wraplength=800
        )
        self.title_label.pack(pady=(0, 10))
        
        # Date label
        self.date_label = tk.Label(
            main_frame,
            text="",
            font=("Helvetica", 12),
            bg=self.bg_color,
            fg="#8888aa"
        )
        self.date_label.pack(pady=(0, 15))
        
        # Image frame
        self.image_frame = tk.Frame(main_frame, bg=self.bg_color)
        self.image_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 15))
        
        # Canvas for image with scrollbars
        self.canvas = tk.Canvas(
            self.image_frame,
            bg=self.bg_color,
            highlightthickness=0
        )
        self.canvas.pack(fill=tk.BOTH, expand=True)
        
        # Loading label
        self.loading_label = tk.Label(
            self.image_frame,
            text="Loading image... Please wait.",
            font=("Helvetica", 14),
            bg=self.bg_color,
            fg=self.fg_color
        )
        self.loading_label.place(relx=0.5, rely=0.5, anchor=tk.CENTER)
        self.loading_label.place_forget()  # Hide initially
        
        # Explanation text (scrollable)
        self.explanation_frame = tk.Frame(main_frame, bg=self.bg_color)
        self.explanation_frame.pack(fill=tk.X, pady=(0, 10))
        
        self.explanation_label = tk.Label(
            self.explanation_frame,
            text="Description:",
            font=("Helvetica", 11, "bold"),
            bg=self.bg_color,
            fg=self.fg_color,
            anchor="w"
        )
        self.explanation_label.pack(anchor="w")
        
        self.explanation_text = scrolledtext.ScrolledText(
            self.explanation_frame,
            height=6,
            font=("Helvetica", 10),
            bg=self.accent_color,
            fg=self.fg_color,
            wrap=tk.WORD,
            relief=tk.FLAT,
            borderwidth=0
        )
        self.explanation_text.pack(fill=tk.X, pady=(5, 0))
        self.explanation_text.config(state=tk.DISABLED)
        
        # Navigation and controls frame
        controls_frame = tk.Frame(main_frame, bg=self.bg_color)
        controls_frame.pack(fill=tk.X, pady=(10, 0))
        
        # Date entry
        date_entry_frame = tk.Frame(controls_frame, bg=self.bg_color)
        date_entry_frame.pack(side=tk.LEFT, padx=(0, 20))
        
        tk.Label(
            date_entry_frame,
            text="Date (YYYY-MM-DD):",
            font=("Helvetica", 10),
            bg=self.bg_color,
            fg=self.fg_color
        ).pack(side=tk.LEFT, padx=(0, 5))
        
        self.date_entry = tk.Entry(
            date_entry_frame,
            width=15,
            bg=self.accent_color,
            fg=self.fg_color,
            insertbackground=self.fg_color,
            relief=tk.FLAT
        )
        self.date_entry.pack(side=tk.LEFT, padx=(0, 5))
        self.date_entry.bind("<Return>", lambda e: self.load_date())
        
        self.go_button = tk.Button(
            date_entry_frame,
            text="Go",
            command=self.load_date,
            bg=self.button_color,
            fg=self.fg_color,
            activebackground=self.highlight_color,
            activeforeground=self.fg_color,
            relief=tk.FLAT,
            padx=15
        )
        self.go_button.pack(side=tk.LEFT)
        
        # Navigation buttons
        nav_frame = tk.Frame(controls_frame, bg=self.bg_color)
        nav_frame.pack(side=tk.LEFT)
        
        self.prev_button = tk.Button(
            nav_frame,
            text="◀ Previous",
            command=self.load_previous_day,
            bg=self.button_color,
            fg=self.fg_color,
            activebackground=self.highlight_color,
            activeforeground=self.fg_color,
            relief=tk.FLAT,
            padx=15,
            pady=5
        )
        self.prev_button.pack(side=tk.LEFT, padx=(0, 10))
        
        self.today_button = tk.Button(
            nav_frame,
            text="Today",
            command=self.load_today,
            bg=self.highlight_color,
            fg=self.fg_color,
            activebackground="#ff6b81",
            activeforeground=self.fg_color,
            relief=tk.FLAT,
            padx=15,
            pady=5
        )
        self.today_button.pack(side=tk.LEFT, padx=(0, 10))
        
        self.next_button = tk.Button(
            nav_frame,
            text="Next ▶",
            command=self.load_next_day,
            bg=self.button_color,
            fg=self.fg_color,
            activebackground=self.highlight_color,
            activeforeground=self.fg_color,
            relief=tk.FLAT,
            padx=15,
            pady=5
        )
        self.next_button.pack(side=tk.LEFT)
        
        # Right side controls
        right_frame = tk.Frame(controls_frame, bg=self.bg_color)
        right_frame.pack(side=tk.RIGHT)
        
        self.open_button = tk.Button(
            right_frame,
            text="🌐 Open in Browser",
            command=self.open_in_browser,
            bg=self.button_color,
            fg=self.fg_color,
            activebackground=self.highlight_color,
            activeforeground=self.fg_color,
            relief=tk.FLAT,
            padx=15,
            pady=5
        )
        self.open_button.pack(side=tk.RIGHT, padx=(0, 10))
        
        self.refresh_button = tk.Button(
            right_frame,
            text="🔄 Refresh",
            command=self.load_current_date,
            bg=self.button_color,
            fg=self.fg_color,
            activebackground=self.highlight_color,
            activeforeground=self.fg_color,
            relief=tk.FLAT,
            padx=15,
            pady=5
        )
        self.refresh_button.pack(side=tk.RIGHT)
        
        # Status bar
        self.status_bar = tk.Label(
            self.root,
            text="Ready",
            font=("Helvetica", 9),
            bg=self.accent_color,
            fg="#8888aa",
            anchor="w",
            padx=10,
            pady=5
        )
        self.status_bar.pack(side=tk.BOTTOM, fill=tk.X)
        
    def update_status(self, message: str):
        """Update the status bar."""
        self.status_bar.config(text=message)
        self.root.update_idletasks()
        
    def show_loading(self, show: bool):
        """Show or hide the loading indicator."""
        if show:
            self.loading_label.place(relx=0.5, rely=0.5, anchor=tk.CENTER)
            self.loading_label.lift()
        else:
            self.loading_label.place_forget()
            
    def load_apod(self, date: str = None):
        """
        Load APOD for a specific date.
        
        Args:
            date: Date in YYYY-MM-DD format or None for today.
        """
        if self.is_loading:
            return
            
        self.is_loading = True
        self.show_loading(True)
        self.update_status("Fetching data from NASA...")
        
        # Run in a separate thread to keep UI responsive
        thread = threading.Thread(target=self._load_apod_thread, args=(date,))
        thread.daemon = True
        thread.start()
        
    def _load_apod_thread(self, date: str = None):
        """Thread function for loading APOD."""
        try:
            if date:
                apod_data = self.client.get_apod(date)
            else:
                apod_data = self.client.get_todays_apod()
                
            if not apod_data:
                self.root.after(0, self._show_error, "No data received from NASA API")
                return
                
            # Update UI with the data
            self.root.after(0, self._update_display, apod_data)
            self.root.after(0, self.update_status, "Loaded successfully")
            
        except requests.exceptions.RequestException as e:
            self.root.after(0, self._show_error, f"Network error: {str(e)}")
        except ValueError as e:
            self.root.after(0, self._show_error, f"Invalid input: {str(e)}")
        except Exception as e:
            self.root.after(0, self._show_error, f"Unexpected error: {str(e)}")
        finally:
            self.root.after(0, lambda: setattr(self, 'is_loading', False))
            self.root.after(0, lambda: self.show_loading(False))
            
    def _update_display(self, apod_data: dict):
        """
        Update the GUI with APOD data.
        
        Args:
            apod_data: Dictionary containing APOD data.
        """
        title = apod_data.get('title', 'Untitled')
        date = apod_data.get('date', 'Unknown date')
        explanation = apod_data.get('explanation', 'No description available.')
        media_type = apod_data.get('media_type', 'image')
        url = apod_data.get('hdurl', apod_data.get('url'))
        
        # Update the date
        try:
            self.current_date = datetime.strptime(date, "%Y-%m-%d")
        except:
            self.current_date = datetime.now()
            
        # Update labels
        self.title_label.config(text=title)
        self.date_label.config(text=f"📅 {date} • {media_type.upper()}")
        
        # Update explanation
        self.explanation_text.config(state=tk.NORMAL)
        self.explanation_text.delete(1.0, tk.END)
        self.explanation_text.insert(1.0, explanation)
        self.explanation_text.config(state=tk.DISABLED)
        
        # Load image
        if media_type == 'image' and url:
            self.image_url = url
            self._load_image(url)
        else:
            # Video or other media type
            self.canvas.delete("all")
            self.canvas.create_text(
                400, 300,
                text=f"Media type: {media_type}\n\nContent available at:\n{url}",
                fill="white",
                font=("Helvetica", 12),
                justify=tk.CENTER
            )
            
    def _load_image(self, url: str):
        """Load an image from URL and display it."""
        self.update_status("Downloading image...")
        
        # Run in a separate thread
        thread = threading.Thread(target=self._load_image_thread, args=(url,))
        thread.daemon = True
        thread.start()
        
    def _load_image_thread(self, url: str):
        """Thread function for loading image."""
        try:
            response = requests.get(url, timeout=15)
            response.raise_for_status()
            
            # Load the image with PIL
            img_data = BytesIO(response.content)
            pil_image = Image.open(img_data)
            
            # Resize to fit canvas
            self.root.after(0, self._display_image, pil_image)
            self.root.after(0, self.update_status, "Image loaded")
            
        except Exception as e:
            self.root.after(0, self._show_error, f"Failed to load image: {str(e)}")
            self.root.after(0, self.update_status, "Image load failed")
            
    def _display_image(self, pil_image):
        """Display a PIL image on the canvas."""
        # Get canvas dimensions
        canvas_width = self.canvas.winfo_width()
        canvas_height = self.canvas.winfo_height()
        
        if canvas_width <= 1 or canvas_height <= 1:
            canvas_width = 800
            canvas_height = 600
            
        # Calculate scaling to fit image while maintaining aspect ratio
        img_width, img_height = pil_image.size
        
        # Add some padding
        padding = 20
        max_width = canvas_width - padding
        max_height = canvas_height - padding
        
        # Calculate scale factor
        scale = min(max_width / img_width, max_height / img_height, 1.0)
        
        # Only resize if image is larger than display area
        if scale < 1.0:
            new_width = int(img_width * scale)
            new_height = int(img_height * scale)
            pil_image = pil_image.resize((new_width, new_height), Image.Resampling.LANCZOS)
            
        # Convert to PhotoImage
        photo = ImageTk.PhotoImage(pil_image)
        
        # Store reference to prevent garbage collection
        self.current_image = photo
        
        # Clear canvas and display image
        self.canvas.delete("all")
        self.canvas.create_image(
            canvas_width // 2,
            canvas_height // 2,
            image=photo,
            anchor=tk.CENTER
        )
        
        # Update scroll region
        self.canvas.config(scrollregion=self.canvas.bbox("all"))
        
    def load_date(self):
        """Load APOD for the date entered in the entry field."""
        date_str = self.date_entry.get().strip()
        if not date_str:
            return
            
        # Validate date format
        try:
            datetime.strptime(date_str, "%Y-%m-%d")
            self.load_apod(date_str)
        except ValueError:
            messagebox.showerror(
                "Invalid Date",
                "Please enter date in YYYY-MM-DD format (e.g., 2024-01-15)"
            )
            
    def load_previous_day(self):
        """Load APOD for the previous day."""
        new_date = self.current_date - timedelta(days=1)
        self.load_apod(new_date.strftime("%Y-%m-%d"))
        
    def load_next_day(self):
        """Load APOD for the next day (up to today)."""
        new_date = self.current_date + timedelta(days=1)
        if new_date > datetime.now():
            messagebox.showinfo("Info", "Cannot go beyond today's date.")
            return
        self.load_apod(new_date.strftime("%Y-%m-%d"))
        
    def load_today(self):
        """Load today's APOD."""
        self.load_apod()
        self.date_entry.delete(0, tk.END)
        self.date_entry.insert(0, datetime.now().strftime("%Y-%m-%d"))
        
    def load_current_date(self):
        """Reload the current date's APOD."""
        if self.current_date:
            self.load_apod(self.current_date.strftime("%Y-%m-%d"))
        
    def open_in_browser(self):
        """Open the current image in default web browser."""
        if self.image_url:
            webbrowser.open(self.image_url)
        else:
            messagebox.showinfo("Info", "No image URL available to open.")
            
    def _show_error(self, message: str):
        """Show an error message."""
        messagebox.showerror("Error", message)
        self.update_status("Error occurred")
        
    def run(self):
        """Start the GUI application."""
        self.root.mainloop()


# Example usage
if __name__ == "__main__":
    # You can replace "DEMO_KEY" with your own NASA API key
    app = APODViewer()
    app.run()
