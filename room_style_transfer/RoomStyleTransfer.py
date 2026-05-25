import cv2
import torch
import numpy as np
from PIL import Image
from diffusers import AutoPipelineForImage2Image


class RoomStyleTransfer:
    def __init__(self, model_id="stabilityai/sdxl-turbo"):
        self.device = "cuda" if torch.cuda.is_available() else "cpu"

        self.pipe = AutoPipelineForImage2Image.from_pretrained(
            model_id,
            torch_dtype=torch.float16 if self.device == "cuda" else torch.float32
        ).to(self.device)

    def extract_frames(self, video_path):
        cap = cv2.VideoCapture(video_path)
        frames = []

        while True:
            ret, frame = cap.read()
            if not ret:
                break

            frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            frames.append(Image.fromarray(frame))

        cap.release()
        return frames

    def save_video(self, frames, output_path, fps=24):
        if not frames:
            raise ValueError("No frames to save")

        w, h = frames[0].size
        fourcc = cv2.VideoWriter_fourcc(*"mp4v")
        out = cv2.VideoWriter(output_path, fourcc, fps, (w, h))

        for f in frames:
            frame = cv2.cvtColor(np.array(f), cv2.COLOR_RGB2BGR)
            out.write(frame)

        out.release()

    def stylize(self, room_video_path, style_video_path, output_path,
                prompt=None, strength=0.65, guidance_scale=5.5):

        if prompt is None:
            prompt = (
                "modern luxury interior room, high-end architectural design, "
                "aesthetic lighting, ultra realistic, 4k"
            )

        room_frames = self.extract_frames(room_video_path)
        style_frames = self.extract_frames(style_video_path)

        stylized_frames = []

        for i, frame in enumerate(room_frames):
            style_ref = style_frames[i % len(style_frames)]
            style_ref = style_ref.resize(frame.size)

            result = self.pipe(
                prompt=prompt,
                image=frame,
                strength=strength,
                guidance_scale=guidance_scale
            ).images[0]

            stylized_frames.append(result)
            print(f"Processed frame {i+1}/{len(room_frames)}")

        self.save_video(stylized_frames, output_path)
        print("✅ Video saved at:", output_path)