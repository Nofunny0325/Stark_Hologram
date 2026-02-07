from OpenGL.GL import *
from OpenGL.GLU import *
import math

class ModelRenderer:
    def draw(self, color, time_tick):
        glLineWidth(2)

        # Normalize colors with appropriate alpha for different elements
        rgba_outer = self._normalize_color(color, 0.3)
        rgba_inner = self._normalize_color(color, 0.6)
        rgba_core = self._normalize_color(color, 0.9)

        # 1. 외부 회전 링
        glPushMatrix()
        glRotatef(time_tick * 0.5, 0, 1, 0)
        self._draw_circle(2.2, rgba_outer, 40)
        glPopMatrix()

        # 2. 내부 수직 링
        glPushMatrix()
        glRotatef(time_tick * 1.2, 1, 0, 0)
        self._draw_circle(1.8, rgba_inner, 30)
        glPopMatrix()

        # 3. 코어 구체
        glPushMatrix()
        glColor4f(rgba_core[0], rgba_core[1], rgba_core[2], rgba_core[3])
        quad = gluNewQuadric()
        gluQuadricDrawStyle(quad, GLU_LINE)
        glRotatef(time_tick, 0, 0, 1)
        gluSphere(quad, 0.8, 16, 16)
        glPopMatrix()

    def _draw_circle(self, radius, rgba, segments):
        glColor4f(rgba[0], rgba[1], rgba[2], rgba[3])
        glBegin(GL_LINE_LOOP)
        for i in range(segments):
            theta = 2.0 * math.pi * i / segments
            glVertex3f(radius * math.cos(theta), radius * math.sin(theta), 0)
        glEnd()

    def _normalize_color(self, color, alpha=1.0):
        """Coerce various color representations into an RGBA list of floats.

        Accepts:
        - color name string, e.g. 'red'
        - list/tuple of numbers or numeric-strings [r,g,b] or [r,g,b,a]
        - single-element list with a color name ['red']
        - dicts containing a 'color' key
        Falls back to cyan if parsing fails.
        """
        color_map = {
            "red": [1.0, 0.2, 0.2, alpha],
            "green": [0.2, 1.0, 0.2, alpha],
            "blue": [0.2, 0.2, 1.0, alpha],
            "cyan": [0.0, 1.0, 1.0, alpha],
            "yellow": [1.0, 1.0, 0.2, alpha],
            "magenta": [1.0, 0.2, 1.0, alpha],
            "white": [1.0, 1.0, 1.0, alpha]
        }

        try:
            # string color name
            if isinstance(color, str):
                return color_map.get(color.lower(), [0.0, 1.0, 1.0, alpha])

            # dict containing color
            if isinstance(color, dict):
                return self._normalize_color(color.get('color', color), alpha)

            # list or tuple
            if isinstance(color, (list, tuple)):
                # single string element like ['red']
                if len(color) == 1 and isinstance(color[0], str):
                    return color_map.get(color[0].lower(), [0.0, 1.0, 1.0, alpha])

                # numeric values (or numeric-strings)
                nums = []
                for i in range(3):
                    try:
                        nums.append(float(color[i]))
                    except Exception:
                        # if an element is a color name, map whole thing
                        if isinstance(color[i], str):
                            return color_map.get(color[i].lower(), [0.0, 1.0, 1.0, alpha])
                        nums.append(0.0)

                return [nums[0], nums[1], nums[2], float(alpha)]

            # fallback
            return [0.0, 1.0, 1.0, alpha]
        except Exception:
            return [0.0, 1.0, 1.0, alpha]