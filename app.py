import tkinter as tk
from tkinter import ttk, messagebox
import requests
import random
from PIL import Image, ImageTk
from io import BytesIO

POKEAPI_BASE = "https://pokeapi.co/api/v2/"

class PokeRandomizerApp(tk.Tk):
    """Tkinter app to display a random Pokémon from a selected generation using PokeAPI."""
    def __init__(self):
        super().__init__()
        self.title("Pokémon Randomizer")
        self.geometry("400x400")
        self.resizable(False, False)

        # Set custom background color
        self.configure(bg="#868583")

        # Set up ttk style for dropdown and button
        style = ttk.Style(self)
        style.theme_use('clam')
        style.configure('TFrame', background="#868583")
        style.configure('TLabel', background="#868583", foreground="white", font=("Impact", 15))
        style.configure('TButton', background="#bdbdbd", foreground="white", font=("Impact", 15), borderwidth=1, focusthickness=3, focuscolor='none')
        style.map('TButton', background=[('active', "#ffffff")], foreground=[('active', 'black')])

        self.generation_var = tk.StringVar()
        self.generations = self.fetch_generations()
        self._setup_widgets()

    def fetch_generations(self):
        """Fetch available Pokémon generations from the PokeAPI."""
        try:
            resp = requests.get(POKEAPI_BASE + "generation/")
            resp.raise_for_status()
            data = resp.json()
            # Map API names to user-friendly labels
            gen_map = {
                "generation-i": "Gen I",
                "generation-ii": "Gen II",
                "generation-iii": "Gen III",
                "generation-iv": "Gen IV",
                "generation-v": "Gen V",
                "generation-vi": "Gen VI",
                "generation-vii": "Gen VII",
                "generation-viii": "Gen VIII",
                "generation-ix": "Gen IX",
            }
            gens = [(gen_map.get(g['name'], g['name'].capitalize()), g['name']) for g in data['results']]
            gens.insert(0, ("All Gens", "all"))
            return gens
        except Exception as e:
            messagebox.showerror("Error", f"Failed to fetch generations: {e}")
            return []

    def fetch_species_for_generation(self, gen_api_name):
        """Fetch all Pokémon species for a given generation name."""
        try:
            resp = requests.get(POKEAPI_BASE + f"generation/{gen_api_name}/")
            resp.raise_for_status()
            data = resp.json()
            return data['pokemon_species']
        except Exception as e:
            messagebox.showerror("Error", f"Failed to fetch Pokémon species: {e}")
            return []

    def fetch_pokemon_data(self, species_name):
        """Fetch Pokémon data (including sprite) by species name."""
        try:
            resp = requests.get(POKEAPI_BASE + f"pokemon/{species_name}/")
            resp.raise_for_status()
            return resp.json()
        except Exception as e:
            messagebox.showerror("Error", f"Failed to fetch Pokémon data: {e}")
            return None

    def _setup_widgets(self):
        """Create and layout all widgets."""
        frame = ttk.Frame(self, style='TFrame')
        frame.pack(pady=20)

        # Title label with white text and black border
        self.title_label = tk.Label(
            self, text="Pokémon Randomizer", font=("Impact", 22),
            bg="#868583", fg="white",
        )
        self.title_label.pack(pady=(10, 0))

        ttk.Label(frame, text="Select Generation:", style='TLabel').pack(side=tk.LEFT, padx=5)
        gen_names = [g[0] for g in self.generations]
        if gen_names:
            self.generation_var.set(gen_names[0])
        self.gen_dropdown = ttk.OptionMenu(frame, self.generation_var, self.generation_var.get(), *(gen_names))
        self.gen_dropdown.pack(side=tk.LEFT, padx=5)

        self.random_btn = ttk.Button(self, text="Random ?", command=self.show_random_pokemon, style='TButton')
        self.random_btn.pack(pady=10)

        # Pokémon name label with white text and black border
        self.pokemon_name_label = tk.Label(
            self, text="", font=("Impact", 18),
            bg="#868583", fg="white",
        )
        self.pokemon_name_label.pack(pady=10)

        self.pokemon_image_label = tk.Label(
            self, bg="#868583",
        )
        self.pokemon_image_label.pack(pady=10)

    def show_random_pokemon(self):
        """Handle the random Pokémon selection and display."""
        gen_api_name = next((g[1] for g in self.generations if g[0] == self.generation_var.get()), None)
        if gen_api_name == "all":
            # Fetch all species from all generations
            all_species = []
            for _, api_name in self.generations:
                if api_name == "all":
                    continue
                all_species.extend(self.fetch_species_for_generation(api_name))
            species = all_species
        else:
            species = self.fetch_species_for_generation(gen_api_name)
        if not gen_api_name:
            messagebox.showerror("Error", "Invalid generation selected.")
            return

        self.random_btn.config(state=tk.DISABLED)
        self.pokemon_name_label.config(text="Loading...", fg="white")
        self.pokemon_image_label.config(image='', text='')

        try:
            if gen_api_name == "all":
                all_species = []
                for _, api_name in self.generations:
                    if api_name == "all":
                        continue
                    all_species.extend(self.fetch_species_for_generation(api_name))
                species = all_species
            else:
                species = self.fetch_species_for_generation(gen_api_name)
            if not species:
                self.pokemon_name_label.config(text="No Pokémon found.", fg="white")
                self.random_btn.config(state=tk.NORMAL)
                return
            poke = random.choice(species)
            poke_name = poke['name'].capitalize()
            species_name = poke['name']
            poke_data = self.fetch_pokemon_data(species_name)
            if not poke_data:
                self.pokemon_name_label.config(text="Failed to load Pokémon.", fg="white")
                self.random_btn.config(state=tk.NORMAL)
                return
            sprite_url = poke_data['sprites']['front_default']
            self.pokemon_name_label.config(text=poke_name, fg="white")
            if sprite_url:
                img_data = requests.get(sprite_url).content
                img = Image.open(BytesIO(img_data)).resize((150, 150))
                photo = ImageTk.PhotoImage(img)
                self.pokemon_image_label.config(image=photo)
                self.pokemon_image_label.image = photo
            else:
                self.pokemon_image_label.config(image='', text='No image available', fg="white")
        except Exception as e:
            self.pokemon_name_label.config(text="Error loading Pokémon.", fg="white")
            messagebox.showerror("Error", f"Failed to fetch Pokémon: {e}")
        finally:
            self.random_btn.config(state=tk.NORMAL)

if __name__ == "__main__":
    app = PokeRandomizerApp()
    app.mainloop()
