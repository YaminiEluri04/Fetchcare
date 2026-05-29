"""
AI Dog Care Chatbot Engine
NLP-based chatbot with keyword matching and intent classification.
"""
import re
import random


INTENTS = {
    'greeting': {
        'patterns': ['hello', 'hi', 'hey', 'good morning', 'good evening', 'howdy', 'greetings', 'hola'],
        'responses': [
            "Hello! 🐾 I'm your FetchCare AI assistant. How can I help you with your dog's care today?",
            "Hey there! 🐶 Welcome to FetchCare! Ask me anything about dog health, nutrition, or training.",
            "Hi! 🎾 I'm here to help with all your dog care needs. What would you like to know?",
        ]
    },
    'farewell': {
        'patterns': ['bye', 'goodbye', 'see you', 'later', 'thanks bye', 'quit'],
        'responses': [
            "Goodbye! 🐾 Take great care of your furry friend!",
            "See you later! 🐶 Remember to give your pup some extra belly rubs today!",
            "Bye! 🦴 Your dog is lucky to have such a caring owner!",
        ]
    },
    'vaccination': {
        'patterns': ['vaccine', 'vaccination', 'shots', 'rabies', 'dhpp', 'bordetella', 'immunization', 'vaccinate'],
        'responses': [
            "💉 **Essential Dog Vaccinations:**\n\n• **Rabies** — Required by law, given at 12-16 weeks\n• **DHPP** (Distemper, Hepatitis, Parainfluenza, Parvovirus) — Core vaccine series\n• **Bordetella** — For dogs in social settings (daycare, parks)\n• **Leptospirosis** — Recommended for outdoor dogs\n• **Canine Influenza** — Recommended for social dogs\n\nPuppies need vaccines every 3-4 weeks until 16 weeks old. Adults need boosters annually or every 3 years depending on the vaccine.",
            "💉 **Vaccination Schedule Tips:**\n\n• 6-8 weeks: First DHPP dose\n• 10-12 weeks: Second DHPP, Bordetella\n• 14-16 weeks: Final DHPP, Rabies\n• Annually: DHPP booster, Bordetella\n• Every 3 years: Rabies booster\n\nAlways consult your vet for a personalized schedule! You can track all vaccinations in the Vaccination Tracker on FetchCare.",
        ]
    },
    'diet': {
        'patterns': ['food', 'diet', 'nutrition', 'feed', 'eat', 'meal', 'hungry', 'kibble', 'raw food', 'protein'],
        'responses': [
            "🍖 **Dog Nutrition Guide:**\n\n• **Protein**: 25-30% of diet (chicken, fish, beef)\n• **Healthy Fats**: 15-20% (fish oil, flaxseed)\n• **Carbs**: Complex carbs (brown rice, sweet potato)\n• **Fiber**: Vegetables (carrots, green beans, pumpkin)\n\n**Feeding Tips:**\n• Puppies: 3-4 meals/day\n• Adults: 2 meals/day\n• Seniors: 2 smaller meals/day\n\nUse our AI Diet Planner for a personalized plan! 🥗",
            "🦴 **Foods to AVOID giving your dog:**\n\n❌ Chocolate (toxic)\n❌ Grapes & Raisins (kidney failure)\n❌ Onions & Garlic (blood cell damage)\n❌ Xylitol sweetener (liver failure)\n❌ Avocado (persin toxicity)\n❌ Cooked bones (splintering risk)\n❌ Alcohol (toxic)\n❌ Caffeine (dangerous)\n\nStick to dog-safe foods and treats! 🍗",
        ]
    },
    'health': {
        'patterns': ['health', 'sick', 'ill', 'disease', 'symptom', 'vet', 'doctor', 'pain', 'fever', 'vomit', 'diarrhea', 'cough'],
        'responses': [
            "🏥 **Common Dog Health Signs to Watch:**\n\n⚠️ **See a vet immediately if your dog shows:**\n• Persistent vomiting or diarrhea\n• Difficulty breathing\n• Sudden collapse or lethargy\n• Bloated abdomen\n• Seizures\n• Not eating for 24+ hours\n\n📋 **Regular health checks should include:**\n• Annual vet visits\n• Dental checkups\n• Weight monitoring\n• Parasite prevention\n\nUse our AI Health Prediction tool to assess your dog's risk factors!",
            "🐕 **Keeping Your Dog Healthy:**\n\n1. **Regular Exercise** — Match to breed needs\n2. **Balanced Diet** — Quality food, proper portions\n3. **Dental Care** — Brush teeth regularly\n4. **Parasite Prevention** — Flea, tick, heartworm meds\n5. **Mental Stimulation** — Puzzle toys, training\n6. **Socialization** — Safe interactions with dogs/people\n7. **Grooming** — Regular baths, nail trims, ear cleaning\n\nPrevention is the best medicine! 💊",
        ]
    },
    'training': {
        'patterns': ['train', 'training', 'command', 'obedience', 'sit', 'stay', 'come', 'behav', 'trick', 'potty', 'house train'],
        'responses': [
            "🎓 **Dog Training Tips:**\n\n**Basic Commands to Teach First:**\n1. **Sit** — Hold treat above nose, move back\n2. **Stay** — Open palm, step back slowly\n3. **Come** — Use excited voice, reward generously\n4. **Down** — Lure with treat to ground\n5. **Leave it** — Essential for safety\n\n**Golden Rules:**\n• Always use positive reinforcement\n• Keep sessions short (5-10 minutes)\n• Be consistent with commands\n• Practice daily\n• Never punish — redirect instead\n\nPatience is key! 🏆",
            "🐾 **Potty Training Guide:**\n\n1. Take puppy out every 2-3 hours\n2. Always go out after meals, naps, and play\n3. Choose a designated potty spot\n4. Praise immediately after they go\n5. Clean accidents with enzyme cleaner\n6. Never punish accidents\n7. Establish a routine\n\n**Timeline:** Most puppies are house-trained by 4-6 months.\n\nConsistency is everything! 💪",
        ]
    },
    'exercise': {
        'patterns': ['exercise', 'walk', 'run', 'play', 'activity', 'energy', 'lazy', 'active', 'outdoor'],
        'responses': [
            "🏃 **Exercise Guidelines by Size:**\n\n🐾 **Small Dogs** (Chihuahua, Pug): 30-60 min/day\n🐾 **Medium Dogs** (Beagle, Corgi): 60-90 min/day\n🐾 **Large Dogs** (Lab, Golden): 60-120 min/day\n🐾 **High-Energy** (Husky, Border Collie): 120+ min/day\n\n**Fun Activities:**\n• Fetch & frisbee\n• Swimming\n• Agility training\n• Hiking\n• Puzzle toys (mental exercise)\n• Tug-of-war\n\nTrack your dog's activities with our Activity Tracker! 📊",
        ]
    },
    'grooming': {
        'patterns': ['groom', 'bath', 'brush', 'nail', 'clean', 'fur', 'coat', 'shed', 'shampoo'],
        'responses': [
            "✨ **Grooming Essentials:**\n\n🛁 **Bathing:** Every 4-8 weeks (or as needed)\n🪮 **Brushing:** 2-3 times/week (daily for long coats)\n💅 **Nails:** Trim every 3-4 weeks\n👂 **Ears:** Check weekly, clean if dirty\n🦷 **Teeth:** Brush 2-3 times/week\n👀 **Eyes:** Wipe gently with damp cloth\n\n**Pro Tips:**\n• Use dog-specific shampoo (not human!)\n• Make grooming a positive experience with treats\n• Start grooming routines when young\n• Watch for skin issues during grooming",
        ]
    },
    'breed': {
        'patterns': ['breed', 'species', 'type of dog', 'what breed', 'breed info', 'labrador', 'golden retriever', 'shepherd'],
        'responses': [
            "🐕 **Popular Dog Breeds:**\n\n1. **Labrador Retriever** — Friendly, active, great family dog\n2. **Golden Retriever** — Intelligent, devoted, loving\n3. **German Shepherd** — Loyal, confident, versatile\n4. **Bulldog** — Calm, courageous, friendly\n5. **Poodle** — Intelligent, elegant, low-shedding\n6. **Beagle** — Merry, friendly, great with kids\n7. **Husky** — Energetic, playful, beautiful\n8. **Corgi** — Playful, bold, affectionate\n\nWant to identify a breed? Try our **AI Breed Detection** tool! Upload a photo and our CNN model will identify the breed! 📸",
        ]
    },
    'emergency': {
        'patterns': ['emergency', 'poison', 'choking', 'bleeding', 'unconscious', 'accident', 'hurt', 'injury', 'bitten', 'swallowed'],
        'responses': [
            "🚨 **DOG EMERGENCY — Act Fast!**\n\n**If your dog is in danger:**\n1. ☎️ **Call your vet or emergency animal hospital IMMEDIATELY**\n2. 📞 **ASPCA Poison Control:** 888-426-4435\n\n**First Aid Tips:**\n• **Choking:** Open mouth carefully, try to dislodge object\n• **Bleeding:** Apply firm pressure with clean cloth\n• **Poison:** Note what was ingested, call poison control\n• **Heatstroke:** Move to shade, offer cool water\n• **Seizure:** Keep away from objects, don't restrain\n\n⚠️ **This is not a substitute for veterinary care. Please seek professional help immediately!**",
        ]
    },
    'thanks': {
        'patterns': ['thank', 'thanks', 'appreciate', 'helpful', 'great', 'awesome', 'amazing'],
        'responses': [
            "You're welcome! 🐾 Happy to help you care for your furry friend! Feel free to ask anything else.",
            "Glad I could help! 🐶 Your dog is lucky to have such a caring owner. Anything else you'd like to know?",
            "My pleasure! 🦴 Remember, I'm always here to help with your dog care questions!",
        ]
    },
    'default': {
        'patterns': [],
        'responses': [
            "🐾 I'm not sure I understood that. Here are some things I can help with:\n\n• 💉 Vaccination schedules\n• 🍖 Diet and nutrition\n• 🏥 Health concerns\n• 🎓 Training tips\n• 🏃 Exercise guidelines\n• ✨ Grooming advice\n• 🐕 Breed information\n• 🚨 Emergency guidance\n\nTry asking about any of these topics!",
            "🤔 I didn't quite catch that. I can help with dog health, diet, training, grooming, vaccinations, and more! What would you like to know? 🐶",
        ]
    }
}


def get_chatbot_response(message):
    """
    Process user message and return AI chatbot response.
    Uses keyword matching and intent classification.
    """
    message_lower = message.lower().strip()

    # Check each intent's patterns
    best_intent = 'default'
    best_score = 0

    for intent, data in INTENTS.items():
        if intent == 'default':
            continue
        for pattern in data['patterns']:
            if pattern in message_lower:
                # Score based on pattern length (longer matches = more specific)
                score = len(pattern)
                if score > best_score:
                    best_score = score
                    best_intent = intent

    response = random.choice(INTENTS[best_intent]['responses'])
    return {
        'intent': best_intent,
        'response': response,
        'confidence': min(95, 60 + best_score * 5) if best_intent != 'default' else 30,
    }
