import cv2, pygame
from pygame.locals import *
from engine_gesture import GestureEngine
from engine_ai import JarvisBrain
from engine_speech import SpeechEngine # 음성 엔진 추가
from renderer import ModelRenderer
from OpenGL.GL import *
from OpenGL.GLU import *
from OpenGL.GLUT import glutInit, glutBitmapCharacter, GLUT_BITMAP_HELVETICA_18
import threading

def main():
    pygame.init()
    # Initialize GLUT for bitmap text rendering
    try:
        glutInit()
    except Exception:
        pass
    display = (1280, 720)
    pygame.display.set_mode(display, DOUBLEBUF | OPENGL)
    pygame.display.set_caption("JARVIS v2.5 - SPEECH CONTROL ENABLED")

    gestures = GestureEngine()
    brain = JarvisBrain()
    speech = SpeechEngine() # 음성 인식 모듈 초기화
    renderer = ModelRenderer()
    cap = cv2.VideoCapture(0)
    
    curr_color = [0.0, 1.0, 1.0, 0.8]
    rot_x, rot_y, zoom = 0, 0, -10
    model_scale = 1.0
    jarvis_msg = "SYSTEM READY. PRESS SPACE TO COMMAND."
    is_listening = False
    ai_action = ""

    def handle_voice():
        nonlocal jarvis_msg, curr_color, is_listening, rot_x, rot_y, model_scale, ai_action
        is_listening = True
        jarvis_msg = "LISTENING..."
        
        user_voice_text = speech.listen() # 음성 인식 실행

        # 명확한 에러 문자열은 AI 호출을 하지 않음
        error_indicators = ["명령 대기 시간 초과", "음성을 이해하지 못했습니다"]
        if user_voice_text is None or any(ind in user_voice_text for ind in error_indicators) or (isinstance(user_voice_text, str) and user_voice_text.startswith("인식 오류")):
            jarvis_msg = user_voice_text or "인식 오류 발생"
        else:
            jarvis_msg = f"YOU: {user_voice_text}"
            # AI에게 텍스트 전달 및 명령 수행
            try:
                ai_response = brain.think(user_voice_text)
                # AI 응답에서 정보 추출
                jarvis_msg = f"JARVIS: {ai_response.get('reply', '')}"
                curr_color = ai_response.get('color', curr_color)

                # 회전 및 스케일 적용
                rot_x = ai_response.get('rotation', [rot_x, rot_y])[0] / 50 if ai_response.get('rotation') else rot_x
                rot_y = ai_response.get('rotation', [rot_x, rot_y])[1] / 50 if ai_response.get('rotation') else rot_y

                model_scale = ai_response.get('scale', model_scale)
                ai_action = ai_response.get('action', '')

                print(f"[AI] 색상: {curr_color}, 회전: {ai_response.get('rotation')}, 스케일: {model_scale}, 액션: {ai_action}")
            except Exception as e:
                jarvis_msg = f"AI 처리 오류: {e}"
        is_listening = False

    while True:
        success, frame = cap.read()
        if not success: break
        frame = cv2.flip(frame, 1)
        res, data = gestures.process(frame)

        if data["count"] > 0:
            rot_x = rot_x * 0.8 + data["rotation"][0] * 0.2
            rot_y = rot_y * 0.8 + data["rotation"][1] * 0.2
            if data["count"] == 2: zoom = zoom * 0.9 + data["zoom"] * 0.1

        for event in pygame.event.get():
            if event.type == QUIT:
                cap.release(); pygame.quit(); return
            # 스페이스바를 누르면 별도 스레드에서 음성 인식 시작 (메인 루프 멈춤 방지)
            if event.type == KEYDOWN and event.key == K_SPACE and not is_listening:
                threading.Thread(target=handle_voice, daemon=True).start()

        # 3D 렌더링 세션
        glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
        glLoadIdentity()
        gluPerspective(45, (display[0]/display[1]), 0.1, 100.0)
        glTranslatef(0, 0, zoom)
        glRotatef(rot_x * 50, 1, 0, 0)
        glRotatef(rot_y * 50, 0, 1, 0)
        glScalef(model_scale, model_scale, model_scale)  # 스케일 적용
        renderer.draw(curr_color, pygame.time.get_ticks() * 0.1)

        # Draw overlay text (jarvis_msg) on the OpenGL window
        def draw_text_2d(text, x, y, color=(1.0, 1.0, 1.0)):
            glMatrixMode(GL_PROJECTION)
            glPushMatrix()
            glLoadIdentity()
            glOrtho(0, display[0], 0, display[1], -1, 1)
            glMatrixMode(GL_MODELVIEW)
            glPushMatrix()
            glLoadIdentity()
            glDisable(GL_DEPTH_TEST)
            glColor3f(color[0], color[1], color[2])
            # Set raster position and draw bitmap characters
            glRasterPos2f(x, y)
            for ch in text:
                glutBitmapCharacter(GLUT_BITMAP_HELVETICA_18, ord(ch))
            glEnable(GL_DEPTH_TEST)
            glPopMatrix()
            glMatrixMode(GL_PROJECTION)
            glPopMatrix()
            glMatrixMode(GL_MODELVIEW)

        overlay_color = (1.0, 0.2, 0.2) if is_listening else (1.0, 1.0, 1.0)
        try:
            draw_text_2d(jarvis_msg, 10, display[1] - 30, overlay_color)
        except Exception:
            pass
        pygame.display.flip()

        # HUD UI 디자인
        cv2.rectangle(frame, (0, 640), (1280, 720), (15, 15, 15), -1)
        status_color = (0, 0, 255) if is_listening else (0, 255, 255)
        cv2.putText(frame, f"> {jarvis_msg}", (40, 690), 
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, status_color, 2)
        cv2.putText(frame, "VOICE REC ACTIVE", (1100, 30), 1, 0.8, (0, 255, 0), 1)
        
        cv2.imshow("JARVIS HUD", frame)
        if cv2.waitKey(1) == ord('q'): break

    cap.release(); pygame.quit()

if __name__ == "__main__": main()