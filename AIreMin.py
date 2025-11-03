import cv2
import mediapipe as mp
mp_drawing = mp.solutions.drawing_utils
mp_drawing_styles = mp.solutions.drawing_styles
mp_pose = mp.solutions.pose
import numpy as np
import time
from pythonosc import osc_message_builder
from pythonosc import udp_client

#osc sender
sender = udp_client.SimpleUDPClient('127.0.0.1', 4560)

# For webcam input:
cap = cv2.VideoCapture(0)
with mp_pose.Pose(
    model_complexity=0,
    min_detection_confidence=0.5,
    min_tracking_confidence=0.5) as pose:
  while cap.isOpened():
    success, image = cap.read()
    if not success:
      print("Ignoring empty camera frame.")
      # If loading a video, use 'break' instead of 'continue'.
      continue

    # To improve performance, optionally mark the image as not writeable to
    # pass by reference.
    image.flags.writeable = False
    image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
    results = pose.process(image)
    if results.pose_landmarks:
        landmarks = results.pose_landmarks.landmark
        keypoint_pos = []
        for i in landmarks:
            # Acquire x, y but don't forget to convert to integer.
            x = int(i.x * image.shape[1])
            y = int(i.y * image.shape[0])
            # Annotate landmarks or do whatever you want.
            cv2.circle(image, (x, y), 5, (255, 0, 0), -1)
            keypoint_pos.append((x, y))

        #izquierda
        nota = keypoint_pos[19][1]
        #derecha
        volumen = keypoint_pos[20][1]
        
        if nota > 800:
          nota = 800
        if nota < 0:
          nota = 40
        if volumen > 800:
          volumen = 800
        if volumen < 0:
          volumen = 0
          
        print("nota ", nota)
        print("volumen ", volumen)

        #Envía msj OSC  
        sender.send_message('/range', [nota, volumen])
        
        cv2.circle(image, keypoint_pos[19], 5, (0, 255, 0), -1)
        cv2.circle(image, keypoint_pos[20], 5, (0, 255, 0), -1)
    
    # Draw the pose annotation on the image.
    image.flags.writeable = True
    image = cv2.cvtColor(image, cv2.COLOR_RGB2BGR)
    #cv2.imshow('MediaPipe Hands', image)
    """"mp_drawing.draw_landmarks(
        image,
        results.pose_landmarks,
        mp_pose.POSE_CONNECTIONS,
        landmark_drawing_spec=mp_drawing_styles.get_default_pose_landmarks_style())"""
    # Flip the image horizontally for a selfie-view display.
    #Ventana video
    cv2.namedWindow('AIreMin', cv2.WINDOW_KEEPRATIO)
    cv2.imshow('AIreMin', cv2.flip(image, 1))
    cv2.resizeWindow('AIreMin', 500, 500)

    if cv2.waitKey(5) & 0xFF == 27:
      break
cap.release()
