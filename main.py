from kivy.app import App
from kivy.lang import Builder
from kivy.uix.screenmanager import ScreenManager, Screen
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.scrollview import ScrollView
from kivy.uix.label import Label
from kivy.uix.image import Image
import json

# Load KV file
Builder.load_file('Wr.kv')

class MainScreen(Screen):
    def __init__(self, **kwargs):
        super(MainScreen, self).__init__(**kwargs)
        self.bind(on_enter=self.load_buttons)
    
    def load_buttons(self, *args):
        # Load data from JSON file
        with open('data1.txt') as f:
            self.data = json.load(f)
        
        # Add buttons for each style
        button_layout = self.ids.button_layout
        button_layout.clear_widgets()
        for style in self.data['Olympic Wrestling']:
            for style_name in style:
                button = Button(text=style_name, size_hint_y=None, height=120, font_size='20sp')
                button.bind(on_release=self.change_screen(style_name))
                button_layout.add_widget(button)

    def change_screen(self, style_name):
        def wrapper(instance):
            self.manager.current = style_name
            self.manager.get_screen(style_name).update_data(style_name)
        return wrapper

class StyleScreen(Screen):
    def __init__(self, **kwargs):
        super(StyleScreen, self).__init__(**kwargs)
        self.bind(on_enter=self.load_buttons)

    def update_data(self, style_name):
        self.style_name = style_name
        self.load_buttons()

    def load_buttons(self, *args):
        button_layout = self.ids.button_layout
        button_layout.clear_widgets()
        
        # Buttons for categories
        for category in ['main_controls', 'technique_up', 'technique_down']:
            button = Button(text=category, size_hint_y=None, height=120, font_size='20sp')
            button.bind(on_release=self.change_screen(category))
            button_layout.add_widget(button)

        # Navigation button to go back to the main screen
        back_button = Button(text="", size_hint_y=None, height=0, font_size='20sp', pos_hint={"center_x": 0.5, "y": 0.05})
        back_button.bind(on_release=self.go_back)
        button_layout.add_widget(back_button)

    def change_screen(self, category):
        def wrapper(instance):
            self.manager.current = f"{self.style_name}_{category}"
            self.manager.get_screen(f"{self.style_name}_{category}").update_data(self.style_name, category)
        return wrapper

    def go_back(self, instance):
        self.manager.current = 'Main'

class CategoryScreen(Screen):
    def __init__(self, **kwargs):
        super(CategoryScreen, self).__init__(**kwargs)
        self.style_name = None
        self.category = None
        self.bind(on_enter=self.load_content)

    def update_data(self, style_name, category):
        self.style_name = style_name
        self.category = category
        self.load_content()

    def load_content(self, *args):
        if self.style_name is None or self.category is None:
            print("Error: style_name or category not set.")
            return

        self.ids.content_layout.clear_widgets()
        try:
            with open('data1.txt') as f:
                data = json.load(f)
                for style in data['Olympic Wrestling']:
                    if self.style_name in style:
                        items = style[self.style_name].get(self.category, [])
                        for item in items:
                            box = BoxLayout(orientation='vertical', size_hint_y=None, height=340)
                            image = Image(source=item.get('picture', ''), size_hint_y=None, height=280)
                            name = Label(text=item.get('name', ''), size_hint_y=None, height=30, font_size='16sp')
                            description = Label(text=item.get('description', ''), size_hint_y=None, height=50, font_size='14sp')
                            box.add_widget(image)
                            box.add_widget(name)
                            box.add_widget(description)
                            self.ids.content_layout.add_widget(box)
        except Exception as e:
            print(f"Error loading content: {e}")

    def go_back(self, instance):
        self.manager.current = f"{self.style_name}"

    def go_back_to_main(self, instance):
        self.manager.current = 'Main'

class WrestlingApp(App):
    def build(self):
        sm = ScreenManager()
        
        # Create screens
        sm.add_widget(MainScreen(name='Main'))
        styles = ['Greco-Roman Style', 'Free Style']
        categories = ['main_controls', 'technique_up', 'technique_down']
        
        for style in styles:
            sm.add_widget(StyleScreen(name=style))
            for category in categories:
                sm.add_widget(CategoryScreen(name=f"{style}_{category}"))
        
        return sm

if __name__ == '__main__':
    WrestlingApp().run()