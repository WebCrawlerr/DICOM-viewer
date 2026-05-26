# editor_widget.py
from PyQt6.QtWidgets import QGraphicsView, QGraphicsScene, QGraphicsPixmapItem, QGraphicsLineItem
from PyQt6.QtGui import QPixmap, QPen, QImage, QPainter # <-- DODANE QImage, QPainter
from PyQt6.QtCore import Qt, QPointF, QRectF # <-- DODANE QRectF

class EditorWidget(QGraphicsView):
    """
    Widget do rysowania 2D.
    Dziedziczy z QGraphicsView i używa QGraphicsScene
    do zarządzania obrazem tła i rysowanymi liniami.
    """
    def __init__(self, parent=None):
        super().__init__(parent)
        
        # Inicjalizacja sceny
        self.scene = QGraphicsScene(self)
        self.setScene(self.scene)
        
        # Przechowuje referencję do obrazu tła
        self.image_item = None
        
        # Pióro używane do rysowania (czerwone, 2 piksele grubości)
        self.pen = QPen(Qt.GlobalColor.red)
        self.pen.setWidth(2)
        
        # Przechowuje ostatnią pozycję myszy podczas rysowania
        self.last_pos = None

    def set_image(self, pixmap: QPixmap):
        """
        Ustawia obraz tła dla sceny.
        Wywoływane przez main_window po zrobieniu stopklatki.
        """
        # Wyczyść scenę z poprzednich rysunków i obrazów
        self.scene.clear()
        
        # Stwórz nowy element z pixmapą i dodaj go do sceny
        self.image_item = QGraphicsPixmapItem(pixmap)
        self.scene.addItem(self.image_item)
        
        # --- ZMIANA W FAZIE 5 ---
        # Ustawiamy granice sceny (sceneRect) na rozmiar obrazka.
        # Jest to KLUCZOWE dla poprawnego zapisu.
        self.scene.setSceneRect(self.image_item.boundingRect())

        # Dopasuj widok do rozmiaru obrazu
        self.fitInView(self.image_item, Qt.AspectRatioMode.KeepAspectRatio)

    def mousePressEvent(self, event):
        """
        Wywoływane po wciśnięciu przycisku myszy.
        Rozpoczyna rysowanie.
        """
        if event.button() == Qt.MouseButton.LeftButton:
            # Pobierz pozycję kliknięcia W WEWNĄTRZ SCENY
            self.last_pos = self.mapToScene(event.pos())

    def mouseMoveEvent(self, event):
        """
        Wywoływane podczas poruszania myszą z wciśniętym przyciskiem.
        Rysuje linię.
        """
        # Sprawdź, czy lewy przycisk jest wciśnięty i czy mamy punkt startowy
        if (event.buttons() & Qt.MouseButton.LeftButton) and self.last_pos:
            # Pobierz aktualną pozycję w scenie
            current_pos = self.mapToScene(event.pos())
            
            # Stwórz linię od ostatniej do aktualnej pozycji
            line = QGraphicsLineItem(self.last_pos.x(), self.last_pos.y(),
                                     current_pos.x(), current_pos.y())
            line.setPen(self.pen)
            
            # Dodaj linię do sceny
            self.scene.addItem(line)
            
            # Zaktualizuj ostatnią pozycję
            self.last_pos = current_pos

    def mouseReleaseEvent(self, event):
        """
        Wywoływane po zwolnieniu przycisku myszy.
        Kończy rysowanie.
        """
        if event.button() == Qt.MouseButton.LeftButton:
            # Zresetuj ostatnią pozycję, aby zatrzymać rysowanie
            self.last_pos = None

    # --- NOWA FUNKCJA (FAZA 5 - ZAPIS) ---
    def save_image(self, filename: str):
        """
        Renderuje całą scenę (tło + linie) i zapisuje ją do pliku.
        """
        # 1. Pobierz dokładne granice sceny (ustawione w set_image)
        rect = self.scene.sceneRect()
        
        # 2. Stwórz nowy, pusty obraz QImage o rozmiarach sceny
        # Używamy formatu z kanałem alfa, aby poprawnie renderować
        image = QImage(
            int(rect.width()), 
            int(rect.height()), 
            QImage.Format.Format_ARGB32_Premultiplied
        )
        # Wypełniamy tło (np. na biało, jeśli obraz nie pokrywa całości)
        image.fill(Qt.GlobalColor.white) 

        # 3. Stwórz QPainter, który będzie rysował na tym QImage
        painter = QPainter(image)
        
        # 4. Zleć scenie wyrenderowanie swojej zawartości
        #    na naszym QPainterze
        self.scene.render(painter)
        
        # 5. Zakończ operacje rysowania
        painter.end()
        
        # 6. Zapisz wynikowy QImage do pliku
        image.save(filename)
