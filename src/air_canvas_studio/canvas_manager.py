import cv2
import numpy as np


class CanvasManager:
    def __init__(self, width=1280, height=720):
        self.w = width
        self.h = height
        self.canvas = np.zeros((self.h, self.w, 3), dtype=np.uint8)
        
        # Palette moderne sur fond sombre
        self.palette = [
            {"name": "Cyan", "color": (255, 204, 0), "bg": (40, 40, 50)},
            {"name": "Neon Pink", "color": (147, 20, 255), "bg": (40, 40, 50)},
            {"name": "Electric Green", "color": (50, 255, 50), "bg": (40, 40, 50)},
            {"name": "Eraser", "color": (0, 0, 0), "bg": (60, 60, 70)}
        ]
        self.current_color = self.palette[0]["color"]
        self.brush_size = 8
        self.eraser_size = 50

    def draw_rounded_rect(self, img, pt1, pt2, color, thickness=-1, radius=15):
        x1, y1 = pt1
        x2, y2 = pt2
        cv2.rectangle(img, (x1 + radius, y1), (x2 - radius, y2), color, thickness)
        cv2.rectangle(img, (x1, y1 + radius), (x2, y2 - radius), color, thickness)
        cv2.circle(img, (x1 + radius, y1 + radius), radius, color, thickness)
        cv2.circle(img, (x2 - radius, y1 + radius), radius, color, thickness)
        cv2.circle(img, (x1 + radius, y2 - radius), radius, color, thickness)
        cv2.circle(img, (x2 - radius, y2 - radius), radius, color, thickness)

    def draw_header(self, frame):
        # Bandeau supérieur opaque moderne
        cv2.rectangle(frame, (0, 0), (self.w, 110), (18, 18, 24), -1)

        cv2.putText(frame, "AIR CANVAS STUDIO", (30, 45), 
                    cv2.FONT_HERSHEY_DUPLEX, 0.7, (240, 240, 240), 1, cv2.LINE_AA)
        cv2.putText(frame, "Virtual Board Mode", (30, 75), 
                    cv2.FONT_HERSHEY_SIMPLEX, 0.45, (140, 140, 160), 1, cv2.LINE_AA)

        for idx, item in enumerate(self.palette):
            x1 = 280 + (idx * 210)
            x2 = x1 + 180
            y1, y2 = 20, 90

            is_active = (self.current_color == item["color"])
            border_color = (255, 255, 255) if is_active else (50, 50, 65)
            border_thickness = 3 if is_active else 1

            self.draw_rounded_rect(frame, (x1, y1), (x2, y2), item["bg"], -1, radius=12)
            self.draw_rounded_rect(frame, (x1, y1), (x2, y2), border_color, border_thickness, radius=12)

            if idx < 3:
                cv2.circle(frame, (x1 + 30, y1 + 35), 10, item["color"], -1)
            else:
                cv2.putText(frame, "X", (x1 + 20, y1 + 43), cv2.FONT_HERSHEY_DUPLEX, 0.7, (200, 200, 200), 2)

            cv2.putText(frame, item["name"], (x1 + 55, y1 + 42),
                        cv2.FONT_HERSHEY_DUPLEX, 0.5, (230, 230, 230), 1, cv2.LINE_AA)

        return frame

    def select_color(self, x, y):
        if y < 110:
            for idx, item in enumerate(self.palette):
                x1 = 280 + (idx * 210)
                x2 = x1 + 180
                if x1 < x < x2:
                    self.current_color = item["color"]

    def blend(self, frame):
        # Création d'un fond de tableau sombre (Ardoise Dark Charcoal)
        board_background = np.full((self.h, self.w, 3), (25, 25, 30), dtype=np.uint8)

        # Superposer le canvas de dessin sur le fond sombre
        gray_canvas = cv2.cvtColor(self.canvas, cv2.COLOR_BGR2GRAY)
        _, mask = cv2.threshold(gray_canvas, 1, 255, cv2.THRESH_BINARY)
        board_background[mask > 0] = self.canvas[mask > 0]

        # Ajouter le bandeau de menu par-dessus
        output = self.draw_header(board_background)
        return output

    def clear(self):
        self.canvas = np.zeros((self.h, self.w, 3), dtype=np.uint8)