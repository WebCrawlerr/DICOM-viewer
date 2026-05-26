# main.py
import sys
from PyQt6.QtWidgets import QApplication
from main_window import MainWindow

def main():
    """
    Główna funkcja uruchomieniowa aplikacji.
    """
    # 1. Stworzenie instancji QApplication - jest to obiekt zarządzający 
    #    całą aplikacją Qt, obsługą zdarzeń itp.
    app = QApplication(sys.argv)
    
    # 2. Stworzenie instancji naszego głównego okna
    window = MainWindow()
    
    # 3. Wyświetlenie okna
    window.show()
    
    # 4. Uruchomienie głównej pętli zdarzeń aplikacji.
    #    Aplikacja będzie działać, dopóki nie zostanie zamknięta.
    #    sys.exit() zapewnia czyste wyjście z programu.
    sys.exit(app.exec())

if __name__ == "__main__":
    main()