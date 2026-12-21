class Announcer():

    def __init__(self, name = "Announcer"):
        self.name = name

    def make_announcement(self, announcement: str):
        """Prints announcements on the games state"""
        print(f"{self.name} - {announcement}")