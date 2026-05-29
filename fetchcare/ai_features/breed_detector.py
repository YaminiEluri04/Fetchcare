"""
AI Breed Detection Engine
Uses pre-trained MobileNetV2 (ImageNet) for real breed classification from uploaded images.
Maps ImageNet dog breed classes to the app's breed database for detailed info.
"""
import torch
import torchvision.transforms as transforms
import torchvision.models as models
from PIL import Image
import io

# Load model once at module level for performance
_model = None

def _get_model():
    global _model
    if _model is None:
        _model = models.mobilenet_v2(weights=models.MobileNet_V2_Weights.DEFAULT)
        _model.eval()
    return _model

# Standard ImageNet preprocessing
_transform = transforms.Compose([
    transforms.Resize(256),
    transforms.CenterCrop(224),
    transforms.ToTensor(),
    transforms.Normalize(mean=[0.485, 0.456, 0.406],
                         std=[0.229, 0.224, 0.225]),
])

# Mapping from ImageNet class indices to our BREED_DATABASE keys
# ImageNet dog breed indices: 151-268
IMAGENET_TO_BREED = {
    151: 'chihuahua', 152: 'cocker_spaniel', 153: 'other', 154: 'other',
    155: 'shih_tzu', 156: 'cocker_spaniel', 157: 'other', 158: 'other',
    159: 'other', 160: 'other', 161: 'other', 162: 'beagle',
    163: 'other', 164: 'other', 165: 'other', 166: 'other',
    167: 'other', 168: 'other', 169: 'other', 170: 'other',
    171: 'other', 172: 'other', 173: 'other', 174: 'other',
    175: 'other', 176: 'other', 177: 'other', 178: 'other',
    179: 'bulldog', 180: 'other', 181: 'other', 182: 'other',
    183: 'other', 184: 'other', 185: 'other', 186: 'other',
    187: 'other', 188: 'other', 189: 'other', 190: 'other',
    191: 'other', 192: 'other', 193: 'other', 194: 'other',
    195: 'bulldog', 196: 'other', 197: 'other', 198: 'other',
    199: 'other', 200: 'other', 201: 'other', 202: 'other',
    203: 'other', 204: 'other', 205: 'golden', 206: 'golden',
    207: 'golden', 208: 'labrador', 209: 'labrador',
    210: 'other', 211: 'other', 212: 'other', 213: 'other',
    214: 'other', 215: 'cocker_spaniel', 216: 'cocker_spaniel',
    217: 'cocker_spaniel', 218: 'cocker_spaniel', 219: 'cocker_spaniel',
    220: 'cocker_spaniel', 221: 'cocker_spaniel',
    222: 'other', 223: 'other', 224: 'other', 225: 'other',
    226: 'other', 227: 'other', 228: 'other', 229: 'other',
    230: 'other', 231: 'border_collie', 232: 'border_collie',
    233: 'other', 234: 'rottweiler', 235: 'german_shepherd',
    236: 'doberman', 237: 'other', 238: 'other', 239: 'other',
    240: 'other', 241: 'other', 242: 'boxer', 243: 'other',
    244: 'other', 245: 'bulldog', 246: 'other', 247: 'other',
    248: 'husky', 249: 'husky', 250: 'husky',
    251: 'dalmatian', 252: 'other', 253: 'other', 254: 'pug',
    255: 'other', 256: 'other', 257: 'other', 258: 'other',
    259: 'pomeranian', 260: 'other', 261: 'other', 262: 'other',
    263: 'corgi', 264: 'corgi', 265: 'poodle', 266: 'poodle',
    267: 'poodle', 268: 'other',
}

# ImageNet class names for dog breeds (indices 151-268)
IMAGENET_CLASS_NAMES = {
    151: 'Chihuahua', 152: 'Japanese Spaniel', 153: 'Maltese', 154: 'Pekinese',
    155: 'Shih-Tzu', 156: 'Blenheim Spaniel', 157: 'Papillon', 158: 'Toy Terrier',
    159: 'Rhodesian Ridgeback', 160: 'Afghan Hound', 161: 'Basset Hound', 162: 'Beagle',
    163: 'Bloodhound', 164: 'Bluetick Coonhound', 165: 'Black-and-Tan Coonhound',
    166: 'Walker Hound', 167: 'English Foxhound', 168: 'Redbone Coonhound',
    169: 'Borzoi', 170: 'Irish Wolfhound', 171: 'Italian Greyhound', 172: 'Whippet',
    173: 'Ibizan Hound', 174: 'Norwegian Elkhound', 175: 'Otterhound', 176: 'Saluki',
    177: 'Scottish Deerhound', 178: 'Weimaraner', 179: 'Staffordshire Bullterrier',
    180: 'American Staffordshire Terrier', 181: 'Bedlington Terrier', 182: 'Border Terrier',
    183: 'Kerry Blue Terrier', 184: 'Irish Terrier', 185: 'Norfolk Terrier',
    186: 'Norwich Terrier', 187: 'Yorkshire Terrier', 188: 'Wire-haired Fox Terrier',
    189: 'Lakeland Terrier', 190: 'Sealyham Terrier', 191: 'Airedale Terrier',
    192: 'Cairn Terrier', 193: 'Australian Terrier', 194: 'Dandie Dinmont',
    195: 'Boston Bull', 196: 'Miniature Schnauzer', 197: 'Giant Schnauzer',
    198: 'Standard Schnauzer', 199: 'Scotch Terrier', 200: 'Tibetan Terrier',
    201: 'Silky Terrier', 202: 'Soft-coated Wheaten Terrier', 203: 'West Highland White Terrier',
    204: 'Lhasa Apso', 205: 'Flat-coated Retriever', 206: 'Curly-coated Retriever',
    207: 'Golden Retriever', 208: 'Labrador Retriever', 209: 'Chesapeake Bay Retriever',
    210: 'German Short-haired Pointer', 211: 'Vizsla', 212: 'English Setter',
    213: 'Irish Setter', 214: 'Gordon Setter', 215: 'Brittany Spaniel',
    216: 'Clumber Spaniel', 217: 'English Springer Spaniel', 218: 'Welsh Springer Spaniel',
    219: 'Cocker Spaniel', 220: 'Sussex Spaniel', 221: 'Irish Water Spaniel',
    222: 'Kuvasz', 223: 'Schipperke', 224: 'Groenendael', 225: 'Malinois',
    226: 'Briard', 227: 'Kelpie', 228: 'Komondor', 229: 'Old English Sheepdog',
    230: 'Shetland Sheepdog', 231: 'Collie', 232: 'Border Collie',
    233: 'Bouvier des Flandres', 234: 'Rottweiler', 235: 'German Shepherd',
    236: 'Doberman', 237: 'Miniature Pinscher', 238: 'Greater Swiss Mountain Dog',
    239: 'Bernese Mountain Dog', 240: 'Appenzeller', 241: 'EntleBucher',
    242: 'Boxer', 243: 'Bull Mastiff', 244: 'Tibetan Mastiff', 245: 'French Bulldog',
    246: 'Great Dane', 247: 'Saint Bernard', 248: 'Eskimo Dog', 249: 'Alaskan Malamute',
    250: 'Siberian Husky', 251: 'Dalmatian', 252: 'Affenpinscher', 253: 'Basenji',
    254: 'Pug', 255: 'Leonberger', 256: 'Newfoundland', 257: 'Great Pyrenees',
    258: 'Samoyed', 259: 'Pomeranian', 260: 'Chow Chow', 261: 'Keeshond',
    262: 'Brabancon Griffon', 263: 'Pembroke Welsh Corgi', 264: 'Cardigan Welsh Corgi',
    265: 'Toy Poodle', 266: 'Miniature Poodle', 267: 'Standard Poodle',
    268: 'Mexican Hairless',
}

# Comprehensive breed knowledge base
BREED_DATABASE = {
    'labrador': {
        'name': 'Labrador Retriever', 'origin': 'Canada',
        'size': 'Large', 'life_span': '10-14 years',
        'temperament': 'Friendly, Active, Outgoing',
        'care_tips': 'Requires daily exercise (1-2 hours), high-protein diet. Prone to hip dysplasia and obesity. Regular grooming needed.',
        'exercise': 'High - needs 1-2 hours of vigorous exercise daily',
        'diet': 'High-quality protein-rich food, 2-3 cups daily. Avoid overfeeding.',
    },
    'golden': {
        'name': 'Golden Retriever', 'origin': 'Scotland',
        'size': 'Large', 'life_span': '10-12 years',
        'temperament': 'Intelligent, Friendly, Devoted',
        'care_tips': 'Requires daily exercise and mental stimulation. Regular brushing for their double coat. Annual health screenings recommended.',
        'exercise': 'High - needs 1-2 hours of daily exercise including swimming',
        'diet': 'Balanced diet with omega fatty acids for coat health, 2-3 cups daily.',
    },
    'german_shepherd': {
        'name': 'German Shepherd', 'origin': 'Germany',
        'size': 'Large', 'life_span': '9-13 years',
        'temperament': 'Loyal, Confident, Courageous',
        'care_tips': 'Needs extensive exercise and training. Prone to hip and elbow dysplasia. Regular vet checkups essential.',
        'exercise': 'Very High - needs 2+ hours of exercise and mental challenges daily',
        'diet': 'High-protein diet with joint supplements, 3-4 cups daily.',
    },
    'bulldog': {
        'name': 'Bulldog', 'origin': 'England',
        'size': 'Medium', 'life_span': '8-10 years',
        'temperament': 'Docile, Willful, Friendly',
        'care_tips': 'Sensitive to heat. Clean facial wrinkles daily. Low exercise needs. Watch for breathing issues.',
        'exercise': 'Low - short walks, avoid hot weather exercise',
        'diet': 'Controlled portions to prevent obesity, 1.5-2 cups daily.',
    },
    'poodle': {
        'name': 'Poodle', 'origin': 'Germany/France',
        'size': 'Variable (Toy/Mini/Standard)', 'life_span': '12-15 years',
        'temperament': 'Intelligent, Active, Alert',
        'care_tips': 'Regular professional grooming every 4-6 weeks. Highly trainable. Needs mental stimulation.',
        'exercise': 'Moderate to High - daily walks and play sessions',
        'diet': 'High-quality food appropriate for size variety, 1-3 cups daily.',
    },
    'beagle': {
        'name': 'Beagle', 'origin': 'England',
        'size': 'Small to Medium', 'life_span': '12-15 years',
        'temperament': 'Merry, Friendly, Curious',
        'care_tips': 'Prone to obesity - control diet carefully. Needs secure yard (will follow scents). Regular ear cleaning.',
        'exercise': 'High - needs 1+ hours of exercise, loves scent games',
        'diet': 'Portion-controlled meals, 1-1.5 cups daily. Prone to overeating.',
    },
    'husky': {
        'name': 'Siberian Husky', 'origin': 'Siberia, Russia',
        'size': 'Medium to Large', 'life_span': '12-14 years',
        'temperament': 'Outgoing, Mischievous, Loyal',
        'care_tips': 'Needs extensive exercise. Heavy shedding - brush daily. Not suited for hot climates. Escape artists.',
        'exercise': 'Very High - needs 2+ hours of vigorous exercise daily',
        'diet': 'High-protein diet for active lifestyle, 2-3 cups daily.',
    },
    'pug': {
        'name': 'Pug', 'origin': 'China',
        'size': 'Small', 'life_span': '13-15 years',
        'temperament': 'Charming, Mischievous, Loving',
        'care_tips': 'Sensitive to heat. Clean facial folds regularly. Watch for breathing and eye problems. Minimal exercise needed.',
        'exercise': 'Low - short walks and indoor play',
        'diet': 'Small portions to prevent obesity, 0.5-1 cup daily.',
    },
    'rottweiler': {
        'name': 'Rottweiler', 'origin': 'Germany',
        'size': 'Large', 'life_span': '8-10 years',
        'temperament': 'Loyal, Confident, Good-natured',
        'care_tips': 'Needs firm training and socialization. Prone to joint issues. Regular exercise essential. Annual heart checkups.',
        'exercise': 'High - needs 1-2 hours of exercise and mental stimulation',
        'diet': 'High-quality protein-rich food with joint supplements, 3-5 cups daily.',
    },
    'corgi': {
        'name': 'Pembroke Welsh Corgi', 'origin': 'Wales',
        'size': 'Small to Medium', 'life_span': '12-15 years',
        'temperament': 'Playful, Bold, Friendly',
        'care_tips': 'Prone to obesity and back problems. Keep weight in check. Moderate exercise. Regular brushing for double coat.',
        'exercise': 'Moderate - daily walks and play, avoid jumping from heights',
        'diet': 'Controlled portions, 1-1.5 cups daily. Watch weight carefully.',
    },
    'doberman': {
        'name': 'Doberman Pinscher', 'origin': 'Germany',
        'size': 'Large', 'life_span': '10-13 years',
        'temperament': 'Loyal, Fearless, Alert',
        'care_tips': 'Needs vigorous daily exercise and firm training. Prone to heart conditions. Regular vet checkups recommended.',
        'exercise': 'Very High - needs 2+ hours of exercise daily',
        'diet': 'High-protein diet, 3-4 cups daily. Monitor for bloat.',
    },
    'boxer': {
        'name': 'Boxer', 'origin': 'Germany',
        'size': 'Large', 'life_span': '10-12 years',
        'temperament': 'Playful, Energetic, Loyal',
        'care_tips': 'Sensitive to extreme temperatures. Needs regular exercise and socialization. Prone to cancer - regular checkups important.',
        'exercise': 'High - needs 1-2 hours of vigorous daily exercise',
        'diet': 'High-quality food, 2-3 cups daily. Avoid foods that cause gas.',
    },
    'dalmatian': {
        'name': 'Dalmatian', 'origin': 'Croatia',
        'size': 'Large', 'life_span': '11-13 years',
        'temperament': 'Energetic, Playful, Sensitive',
        'care_tips': 'Very high energy - needs extensive exercise. Prone to deafness. Requires a low-purine diet.',
        'exercise': 'Very High - needs 2+ hours of exercise daily, great running partner',
        'diet': 'Low-purine diet essential, 2-3 cups daily.',
    },
    'pomeranian': {
        'name': 'Pomeranian', 'origin': 'Germany/Poland',
        'size': 'Small', 'life_span': '12-16 years',
        'temperament': 'Lively, Playful, Friendly',
        'care_tips': 'Regular brushing for thick double coat. Watch for dental issues. Prone to luxating patella.',
        'exercise': 'Low to Moderate - short daily walks and indoor play',
        'diet': 'Small breed formula, 0.25-0.5 cup daily.',
    },
    'border_collie': {
        'name': 'Border Collie', 'origin': 'Scotland/England',
        'size': 'Medium', 'life_span': '12-15 years',
        'temperament': 'Intelligent, Energetic, Responsive',
        'care_tips': 'Extremely intelligent - needs extensive mental stimulation. Prone to hip dysplasia. Regular grooming needed.',
        'exercise': 'Very High - needs 2+ hours including mental challenges',
        'diet': 'High-energy food, 2-3 cups daily.',
    },
    'chihuahua': {
        'name': 'Chihuahua', 'origin': 'Mexico',
        'size': 'Small', 'life_span': '14-16 years',
        'temperament': 'Charming, Graceful, Sassy',
        'care_tips': 'Sensitive to cold. Prone to dental issues. Needs gentle handling. Watch for hypoglycemia.',
        'exercise': 'Low - short daily walks and indoor play',
        'diet': 'Small breed formula, 0.25-0.5 cup daily.',
    },
    'shih_tzu': {
        'name': 'Shih Tzu', 'origin': 'China/Tibet',
        'size': 'Small', 'life_span': '10-18 years',
        'temperament': 'Affectionate, Playful, Outgoing',
        'care_tips': 'Daily brushing for long coat. Prone to eye and breathing issues. Regular grooming appointments needed.',
        'exercise': 'Low - short walks and indoor activities',
        'diet': 'Small breed formula, 0.5-1 cup daily.',
    },
    'cocker_spaniel': {
        'name': 'Cocker Spaniel', 'origin': 'England/USA',
        'size': 'Medium', 'life_span': '10-14 years',
        'temperament': 'Gentle, Smart, Happy',
        'care_tips': 'Regular ear cleaning essential. Prone to ear infections. Regular grooming for coat. Watch for eye problems.',
        'exercise': 'Moderate to High - daily walks and play sessions',
        'diet': 'Balanced diet, 1.5-2.5 cups daily.',
    },
    'dachshund': {
        'name': 'Dachshund', 'origin': 'Germany',
        'size': 'Small', 'life_span': '12-16 years',
        'temperament': 'Clever, Stubborn, Devoted',
        'care_tips': 'Prone to back problems (IVDD). Avoid jumping and stairs. Keep weight in check. Regular dental care.',
        'exercise': 'Moderate - daily walks, avoid high-impact activities',
        'diet': 'Controlled portions, 0.5-1.5 cups daily. Prevent obesity.',
    },
    'mixed': {
        'name': 'Mixed Breed', 'origin': 'Various',
        'size': 'Variable', 'life_span': '10-15 years',
        'temperament': 'Varies by individual',
        'care_tips': 'Regular vet checkups, balanced diet, daily exercise, and lots of love!',
        'exercise': 'Moderate - adjust based on energy level',
        'diet': 'Balanced high-quality food appropriate for size.',
    },
    'other': {
        'name': 'Rare/Uncommon Breed', 'origin': 'Various',
        'size': 'Variable', 'life_span': '10-15 years',
        'temperament': 'Varies by breed',
        'care_tips': 'Consult your vet for breed-specific care recommendations. Regular checkups, balanced diet, and daily exercise.',
        'exercise': 'Moderate - adjust based on energy level and size',
        'diet': 'Balanced high-quality food appropriate for size and age.',
    },
}

DOG_CLASS_RANGE = range(151, 269)  # ImageNet indices for dog breeds


def detect_breed(image_file=None):
    """
    Detect dog breed from an uploaded image using pre-trained MobileNetV2.
    Returns breed data with confidence score and top-3 predictions.
    """
    if image_file is None:
        return _fallback_result()

    try:
        # Read and preprocess the image
        image_data = image_file.read()
        image_file.seek(0)  # Reset file pointer for any later use
        img = Image.open(io.BytesIO(image_data)).convert('RGB')
        input_tensor = _transform(img).unsqueeze(0)

        # Run inference
        model = _get_model()
        with torch.no_grad():
            outputs = model(input_tensor)
            probabilities = torch.nn.functional.softmax(outputs[0], dim=0)

        # Get top predictions among DOG classes only
        dog_probs = {}
        for idx in DOG_CLASS_RANGE:
            dog_probs[idx] = probabilities[idx].item()

        # Sort by probability
        sorted_preds = sorted(dog_probs.items(), key=lambda x: x[1], reverse=True)

        # Top prediction
        top_idx, top_prob = sorted_preds[0]
        breed_key = IMAGENET_TO_BREED.get(top_idx, 'other')
        imagenet_name = IMAGENET_CLASS_NAMES.get(top_idx, 'Unknown')
        breed_info = BREED_DATABASE.get(breed_key, BREED_DATABASE['other'])

        # Normalize confidence: scale the top dog-class probability relative to total dog probability
        total_dog_prob = sum(p for _, p in sorted_preds)
        if total_dog_prob > 0:
            confidence = round((top_prob / total_dog_prob) * 100, 1)
        else:
            confidence = round(top_prob * 100, 1)
        confidence = min(confidence, 99.5)

        # Top-3 alternative predictions (deduplicate by breed_key)
        alt_predictions = []
        seen_breeds = {breed_key}
        for alt_idx, alt_prob in sorted_preds[1:]:
            alt_breed_key = IMAGENET_TO_BREED.get(alt_idx, 'other')
            if alt_breed_key in seen_breeds:
                continue
            seen_breeds.add(alt_breed_key)
            alt_breed_info = BREED_DATABASE.get(alt_breed_key, BREED_DATABASE['other'])
            alt_conf = round((alt_prob / total_dog_prob) * 100, 1) if total_dog_prob > 0 else round(alt_prob * 100, 1)
            alt_predictions.append({
                'breed': alt_breed_info['name'],
                'confidence': alt_conf,
                'imagenet_class': IMAGENET_CLASS_NAMES.get(alt_idx, 'Unknown'),
            })
            if len(alt_predictions) >= 2:
                break

        return {
            'breed': breed_info['name'],
            'breed_key': breed_key,
            'confidence': confidence,
            'imagenet_class': imagenet_name,
            'origin': breed_info['origin'],
            'size': breed_info['size'],
            'life_span': breed_info['life_span'],
            'temperament': breed_info['temperament'],
            'care_tips': breed_info['care_tips'],
            'exercise': breed_info['exercise'],
            'diet': breed_info['diet'],
            'alternative_predictions': alt_predictions,
            'model_info': {
                'model': 'MobileNetV2 (ImageNet Pre-trained)',
                'architecture': 'MobileNetV2 - Inverted Residuals',
                'training_data': '1000 classes, 1.2M images (ImageNet)',
                'accuracy': '71.8% Top-1 on ImageNet'
            }
        }
    except Exception as e:
        print(f"Breed detection error: {e}")
        return _fallback_result()


def _fallback_result():
    """Return a fallback result when detection fails."""
    breed_info = BREED_DATABASE['mixed']
    return {
        'breed': breed_info['name'],
        'breed_key': 'mixed',
        'confidence': 0,
        'imagenet_class': 'N/A',
        'origin': breed_info['origin'],
        'size': breed_info['size'],
        'life_span': breed_info['life_span'],
        'temperament': breed_info['temperament'],
        'care_tips': breed_info['care_tips'],
        'exercise': breed_info['exercise'],
        'diet': breed_info['diet'],
        'alternative_predictions': [],
        'model_info': {
            'model': 'MobileNetV2 (ImageNet Pre-trained)',
            'architecture': 'MobileNetV2 - Inverted Residuals',
            'training_data': '1000 classes, 1.2M images (ImageNet)',
            'accuracy': '71.8% Top-1 on ImageNet'
        }
    }


def get_breed_info(breed_key):
    """Get info for a known breed."""
    return BREED_DATABASE.get(breed_key, BREED_DATABASE['other'])
