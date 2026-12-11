import os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter


DATASET_DIR = os.path.dirname(os.path.abspath(__file__))
CATEGORIES = [
    'Plumbing',
    'Electrical',
    'Furniture',
    'Cleanliness',
    'Infrastructure Damage',
    'Water Leakage'
]


def generate_campus_dataset(samples_per_class=40):
    """
    Generates a realistic labeled campus infrastructure dataset containing visual features
    and textures characteristic of facility problem domains.
    """
    print(f"Generating labeled dataset across {len(CATEGORIES)} categories in {DATASET_DIR}...")
    rng = np.random.default_rng(42)

    for category in CATEGORIES:
        cat_dir = os.path.join(DATASET_DIR, category.replace(' ', '_'))
        os.makedirs(cat_dir, exist_ok=True)

        for i in range(samples_per_class):
            img = Image.new('RGB', (224, 224), color=(240, 240, 240))
            draw = ImageDraw.Draw(img)

            if category == 'Plumbing':
                # Silver/gray pipe cylinders, copper fittings, blue valve handles
                base_color = rng.integers(160, 200)
                draw.rectangle([0, 0, 224, 224], fill=(base_color, base_color + 5, base_color + 10))
                # Draw vertical and horizontal metallic pipe lines
                pipe_x = rng.integers(50, 160)
                pipe_w = rng.integers(20, 45)
                draw.rectangle([pipe_x, 0, pipe_x + pipe_w, 224], fill=(180, 190, 205), outline=(130, 140, 155))
                # Add brass / copper joint
                draw.rectangle([pipe_x - 5, 80, pipe_x + pipe_w + 5, 120], fill=(205, 133, 63))
                # Blue circular valve wheel
                draw.ellipse([pipe_x - 15, 85, pipe_x + 15, 115], fill=(30, 144, 255))

            elif category == 'Electrical':
                # Switchboard box, colorful wires (red, yellow, blue, black)
                draw.rectangle([0, 0, 224, 224], fill=(235, 235, 240))
                # Electrical box housing
                draw.rectangle([30, 30, 194, 194], fill=(210, 210, 215), outline=(80, 80, 85), width=2)
                # Circuit breakers
                for b_idx in range(4):
                    bx = 45 + b_idx * 35
                    draw.rectangle([bx, 50, bx + 25, 110], fill=(35, 35, 40))
                    draw.rectangle([bx + 5, 75, bx + 20, 95], fill=(255, 69, 0))  # Orange toggle
                # Loose wires running down
                for _ in range(5):
                    wire_color = rng.choice([(220, 20, 60), (255, 215, 0), (30, 144, 255), (20, 20, 20)])
                    start_x = rng.integers(40, 180)
                    draw.line([(start_x, 115), (start_x + rng.integers(-20, 20), 210)], fill=tuple(wire_color), width=3)

            elif category == 'Furniture':
                # Brown wood grain, wooden slats, metal frame legs
                wood_base = (139 + rng.integers(-15, 15), 69 + rng.integers(-10, 10), 19)
                draw.rectangle([0, 0, 224, 224], fill=wood_base)
                # Wood grain horizontal lines
                for y in range(0, 224, 12):
                    g_color = (wood_base[0] - 25, wood_base[1] - 15, wood_base[2])
                    draw.line([(0, y), (224, y + rng.integers(-3, 3))], fill=g_color, width=2)
                # Metal support leg
                draw.line([(40, 60), (40, 224)], fill=(40, 40, 45), width=8)
                draw.line([(184, 60), (184, 224)], fill=(40, 40, 45), width=8)

            elif category == 'Cleanliness':
                # Floor with scattered trash, crumpled paper, plastic bottles
                draw.rectangle([0, 0, 224, 224], fill=(225, 220, 215))
                # Floor tiles grid
                for grid in range(0, 224, 45):
                    draw.line([(grid, 0), (grid, 224)], fill=(195, 190, 185), width=1)
                    draw.line([(0, grid), (224, grid)], fill=(195, 190, 185), width=1)
                # Scattered litter polygons
                for _ in range(12):
                    lx, ly = rng.integers(20, 200), rng.integers(20, 200)
                    l_color = rng.choice([(255, 255, 255), (255, 69, 0), (50, 205, 50), (100, 100, 100)])
                    draw.polygon([(lx, ly), (lx + 14, ly - 6), (lx + 8, ly + 12)], fill=tuple(l_color), outline=(70, 70, 70))

            elif category == 'Infrastructure Damage':
                # Concrete wall with dark jagged cracks, fissures, spalled plaster
                draw.rectangle([0, 0, 224, 224], fill=(175, 175, 175))
                # Add concrete noise
                for _ in range(30):
                    px, py = rng.integers(0, 224), rng.integers(0, 224)
                    draw.point((px, py), fill=(140, 140, 140))
                # Main jagged crack running through
                crack_points = [(rng.integers(90, 130), 0)]
                cur_x, cur_y = crack_points[0]
                while cur_y < 224:
                    cur_y += rng.integers(15, 30)
                    cur_x += rng.integers(-18, 18)
                    crack_points.append((cur_x, min(cur_y, 224)))
                draw.line(crack_points, fill=(35, 30, 25), width=3)
                # Side fracture branch
                branch_pt = crack_points[len(crack_points)//2]
                draw.line([branch_pt, (branch_pt[0] + 40, branch_pt[1] + 35)], fill=(45, 40, 35), width=2)

            elif category == 'Water Leakage':
                # Damp wall with dark puddle, water reflection rings, droplets
                draw.rectangle([0, 0, 224, 224], fill=(215, 225, 235))
                # Water stain / puddle ellipse
                draw.ellipse([30, 110, 194, 210], fill=(70, 130, 180, 200), outline=(30, 70, 110), width=2)
                # Inner reflection ring
                draw.ellipse([55, 130, 170, 195], fill=(100, 160, 210))
                # Ceiling water drop drip path
                draw.line([(112, 10), (112, 115)], fill=(30, 144, 255), width=2)
                draw.ellipse([108, 110, 116, 120], fill=(0, 100, 200))

            img_path = os.path.join(cat_dir, f"{category.lower().replace(' ', '_')}_{i:03d}.jpg")
            img.save(img_path, quality=95)

    print("Dataset generation completed successfully.")


if __name__ == '__main__':
    generate_campus_dataset()
