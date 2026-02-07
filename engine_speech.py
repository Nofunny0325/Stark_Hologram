import speech_recognition as sr

class SpeechEngine:
    def __init__(self):
        self.recog = sr.Recognizer()

    def listen(self):
        """Listen from the default microphone and return a recognized Korean string.

        Returns the recognized text on success, or None on failure. Prints diagnostic
        messages for debugging.
        """
        try:
            with sr.Microphone() as source:
                # 배경 소음 적응 시간
                self.recog.adjust_for_ambient_noise(source, duration=0.5)
                print("자비스가 듣고 있습니다... (말씀하세요)")
                try:
                    # 5초 동안 입력이 없으면 타임아웃
                    audio = self.recog.listen(source, timeout=5, phrase_time_limit=5)
                except sr.WaitTimeoutError:
                    print("[SpeechEngine] 시간 초과: 음성 입력 없음")
                    return None

            # Google Web Speech API 사용 (한국어 설정)
            try:
                text = self.recog.recognize_google(audio, language='ko-KR')
                print(f"[SpeechEngine] 인식 결과: {text}")
                return text
            except sr.UnknownValueError:
                print("[SpeechEngine] 음성을 이해하지 못했습니다")
                return None
            except sr.RequestError as e:
                print(f"[SpeechEngine] API 요청 오류: {e}")
                return None
            except Exception as e:
                print(f"[SpeechEngine] 알 수 없는 오류: {e}")
                return None
        except Exception as e:
            print(f"[SpeechEngine] 마이크 초기화 오류: {e}")
            return None