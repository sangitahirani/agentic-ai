import torch
from diffusers import AutoPipelineForImage2Image
from PIL import Image


class BalconyMakeoverTurbo:
    def __init__(self):
        self.device = "cuda" if torch.cuda.is_available() else "cpu"

        print(f"Using device: {self.device}")
        print("Loading SDXL Turbo model...")

        self.pipe = AutoPipelineForImage2Image.from_pretrained(
            "stabilityai/sdxl-turbo",
            torch_dtype=torch.float16 if self.device == "cuda" else torch.float32,
            variant="fp16" if self.device == "cuda" else None
        )

        self.pipe = self.pipe.to(self.device)

    def load_image(self, image_path):
        image = Image.open(image_path).convert("RGB")
        image = image.resize((512, 512))
        return image

    def generate(self, image_path, prompt, strength=0.5):
        init_image = self.load_image(image_path)

        print("Generating balcony makeover...")

        result = self.pipe(
            prompt=prompt,
            image=init_image,
            strength=strength,
            num_inference_steps=2,  # turbo = very fast
            guidance_scale=0.0      # turbo works best with 0
        ).images[0]

        output_path = "bedroom_makeover_turbo.png"
        result.save(output_path)

        print(f"Saved at {output_path}")
        return output_path


# =========================
# RUN
# =========================

if __name__ == "__main__":
    agent = BalconyMakeoverTurbo()

    prompt = """
A cozy modern bedroom with a large comfortable bed placed in the center of the room.
The bed has many soft plush pillows and a cozy textured throw blanket, creating a warm and inviting feel.

Both sides of the bed have matching wooden bedside tables, each with elegant warm-glowing lamps that emit soft golden light.

Above the bed is a beautiful blue wallpaper wall with subtle floral patterns, adding an aesthetic and calming visual focus to the room.

The room features minimalist wooden furniture with a clean and organized layout.
Aesthetic decor includes small indoor plants placed on the bedside tables, along with candles and a few books.

The floor has a soft carpet in warm neutral tones, enhancing the cozy atmosphere.

Soft natural light enters through partially covered curtains, blending with warm artificial lighting from lamps.

The overall atmosphere is calm, luxurious, and highly cozy with realistic, cinematic lighting and ultra-detailed interior design."""

    agent.generate(
        image_path="/Users/skynetworktelevisionlimited/Downloads/genai-project/balcony_agent/bedroom.jpeg",  # 🔁 replace with your image path
        prompt=prompt,
        strength=0.6
    )