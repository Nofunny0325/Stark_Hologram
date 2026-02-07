import cv2
import numpy as np
from mediapipe.tasks.python.vision import hand_landmarker
from mediapipe.tasks.python import BaseOptions
import urllib.request
import os
import time

class GestureEngine:
    def __init__(self):
        # Download the hand landmarker model if it doesn't exist
        model_path = "hand_landmarker.task"
        if not os.path.exists(model_path):
            model_url = "https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/float16/1/hand_landmarker.task"
            print(f"Downloading hand landmarker model...")
            urllib.request.urlretrieve(model_url, model_path)
            print(f"Model downloaded to {model_path}")
        
        base_options = BaseOptions(model_asset_path=model_path)
        options = hand_landmarker.HandLandmarkerOptions(
            base_options=base_options,
            num_hands=2,
            min_hand_detection_confidence=0.7
        )
        self.hands = hand_landmarker.HandLandmarker.create_from_options(options)
        
        # 손 인식 상태 관리
        self.hand_detect_start_time = None  # 손 처음 감지된 시간
        self.hands_locked = False  # 1초 후 손 잠금
        self.last_hand_count = 0  # 마지막 손 개수
        self.is_paused = False  # 주먹쥐었을 때 멈춤 상태
        self.fist_start_time = None  # 주먹 감지 시작 시간
    
    def _is_fist(self, hand_landmarks):
        """손가락이 펼쳐져 있는지 확인 (주먹인지)"""
        # 손가락 끝 포인트들 (인덱스): 4(엄지), 8(검지), 12(중지), 16(약지), 20(새끼)
        finger_tips = [4, 8, 12, 16, 20]
        # 손가락 기부 포인트들 (밑부분): 2, 6, 10, 14, 18
        finger_bases = [2, 6, 10, 14, 18]
        
        # 각 손가락이 펼쳐져 있는지 확인
        extended_fingers = 0
        for tip_idx, base_idx in zip(finger_tips, finger_bases):
            # 손가락 끝이 밑부분보다 위(y좌표가 작음)에 있으면 펼쳐진 것
            if hand_landmarks[tip_idx].y < hand_landmarks[base_idx].y:
                extended_fingers += 1
        
        # 손가락이 2개 이상 펼쳐져 있으면 펼친 손, 아니면 주먹
        return extended_fingers < 2
    
    def process(self, frame):
        frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        h, w = frame_rgb.shape[:2]
        
        import mediapipe as mp
        mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=frame_rgb)
        results = self.hands.detect(mp_image)
        
        current_time = time.time()
        current_hand_count = len(results.hand_landmarks) if results.hand_landmarks else 0
        
        # 손이 없으면 상태 리셋
        if current_hand_count == 0:
            self.hand_detect_start_time = None
            self.hands_locked = False
            self.last_hand_count = 0
            self.is_paused = False
            self.fist_start_time = None
            data = {"count": 0, "rotation": [0, 0], "zoom": -10, "paused": False, "locked": False}
            return results, data
        
        # 손이 새로 감지된 경우
        if current_hand_count > self.last_hand_count:
            self.hand_detect_start_time = current_time
            self.hands_locked = False
        
        self.last_hand_count = current_hand_count
        
        # 1초 후 손 잠금
        if (self.hand_detect_start_time is not None and 
            current_time - self.hand_detect_start_time >= 1.0 and 
            not self.hands_locked):
            self.hands_locked = True
        
        # 양손이 주먹 상태인지 확인
        both_fists = False
        if self.hands_locked and current_hand_count == 2:
            hand1_landmarks = results.hand_landmarks[0]
            hand2_landmarks = results.hand_landmarks[1]
            if self._is_fist(hand1_landmarks) and self._is_fist(hand2_landmarks):
                both_fists = True
                if self.fist_start_time is None:
                    self.fist_start_time = current_time
            else:
                self.fist_start_time = None
        else:
            self.fist_start_time = None
        
        # 주먹 상태가 0.3초 이상 지속되면 멈춤/재생 토글
        if both_fists and self.fist_start_time is not None:
            if current_time - self.fist_start_time >= 0.3:
                self.is_paused = not self.is_paused
                self.fist_start_time = None
        
        # 잠금이 해제되면 데이터 반환하지 않음
        if not self.hands_locked:
            data = {"count": 0, "rotation": [0, 0], "zoom": -10, "paused": False, "locked": False}
            return results, data
        
        data = {"count": current_hand_count, "rotation": [0, 0], "zoom": -10, "paused": self.is_paused, "locked": True}
        
        if results.hand_landmarks and self.hands_locked:
            h1 = results.hand_landmarks[0]
            # 회전: 검지 끝(8번) 기준
            data["rotation"] = [(h1[8].y - 0.5) * 60, (h1[8].x - 0.5) * 60]
            
            if current_hand_count == 2:
                h2 = results.hand_landmarks[1]
                dist = np.linalg.norm(np.array([h1[8].x, h1[8].y]) - np.array([h2[8].x, h2[8].y]))
                data["zoom"] = -30 + (dist * 50)
        
        return results, data