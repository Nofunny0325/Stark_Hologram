from openai import OpenAI
import os
from dotenv import load_dotenv
import json

load_dotenv()

class JarvisBrain:
    def __init__(self):
        self.client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
        self.history = [{"role": "system", "content": """당신은 자비스입니다. 짧고 유능하게 대답하세요.
        
사용자의 명령을 분석하고 다음 JSON 형식으로 반응하세요:
{
    "reply": "사용자에게 할 대답 (짧게)",
    "color": "색상 (red, green, blue, cyan, yellow, magenta, white 중 하나)",
    "rotation": [회전_x, 회전_y],
    "scale": 크기_배수 (0.5 ~ 2.0),
    "action": "회전|확대|축소|변색|맨소|인사|춤|정지 중 하나 또는 빈 문자열"
}

예시:
- "빨간색으로 해줘" → {"reply":"빨간색으로 변경했습니다","color":"red","rotation":[0,0],"scale":1,"action":"변색"}
- "돌려줘" → {"reply":"회전시키겠습니다","color":"cyan","rotation":[45,45],"scale":1,"action":"회전"}
- "커져" → {"reply":"확대하겠습니다","color":"cyan","rotation":[0,0],"scale":1.5,"action":"확대"}
"""}]

    def think(self, text):
        try:
            self.history.append({"role": "user", "content": text})
            response = self.client.chat.completions.create(model="gpt-4o", messages=self.history)
            reply = response.choices[0].message.content
            
            # JSON 응답 파싱 시도
            response_data = self._parse_response(reply)
            
            self.history.append({"role": "assistant", "content": reply})
            
            return response_data
        except Exception as e:
            return {
                "reply": f"에러 발생: {str(e)}", 
                "color": "cyan",
                "rotation": [0, 0],
                "scale": 1.0,
                "action": ""
            }
    
    def _parse_response(self, reply):
        """AI 응답에서 JSON 추출 및 파싱"""
        try:
            # JSON 객체 찾기
            start_idx = reply.find('{')
            end_idx = reply.rfind('}') + 1
            
            if start_idx != -1 and end_idx > start_idx:
                json_str = reply[start_idx:end_idx]
                data = json.loads(json_str)
            else:
                # JSON이 없으면 기본값 반환
                data = {
                    "reply": reply,
                    "color": "cyan",
                    "rotation": [0, 0],
                    "scale": 1.0,
                    "action": ""
                }
            
            # 색상을 RGB 배열로 변환
            color_map = {
                "red": [1.0, 0.2, 0.2, 0.8],
                "green": [0.2, 1.0, 0.2, 0.8],
                "blue": [0.2, 0.2, 1.0, 0.8],
                "cyan": [0.0, 1.0, 1.0, 0.8],
                "yellow": [1.0, 1.0, 0.2, 0.8],
                "magenta": [1.0, 0.2, 1.0, 0.8],
                "white": [1.0, 1.0, 1.0, 0.8]
            }
            
            color_key = data.get("color", "cyan").lower()
            data["color"] = color_map.get(color_key, color_map["cyan"])
            
            # 회전값 검증
            if "rotation" not in data or not isinstance(data["rotation"], list):
                data["rotation"] = [0, 0]
            
            # 스케일 검증 (0.5 ~ 2.0 범위)
            scale = data.get("scale", 1.0)
            data["scale"] = max(0.5, min(2.0, float(scale)))
            
            return data
        except Exception as e:
            print(f"JSON 파싱 오류: {e}")
            return {
                "reply": reply,
                "color": [0.0, 1.0, 1.0, 0.8],
                "rotation": [0, 0],
                "scale": 1.0,
                "action": ""
            }