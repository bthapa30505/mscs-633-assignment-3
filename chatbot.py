#!/usr/bin/env python3
"""
TerminalBot - A minimal terminal chatbot using ChatterBot
Usage: python3 chatbot.py [--train] [--clear]
"""

import os
import sys
import argparse
import warnings
from chatterbot import ChatBot
from chatterbot.trainers import ChatterBotCorpusTrainer, ListTrainer

# Suppress SQLAlchemy warnings
warnings.filterwarnings('ignore', category=UserWarning, module='sqlalchemy')
warnings.filterwarnings('ignore', message='.*SAWarning.*')
warnings.filterwarnings('ignore', message='.*Object of type.*not in session.*')
warnings.filterwarnings('ignore', message='.*autoflush.*')

# Also suppress SQLAlchemy warnings at the module level
import sqlalchemy
sqlalchemy.engine.Engine.echo = False


#TerminalBot class is the main class that contains the chatbot and the methods to train the chatbot and get responses
class TerminalBot:
    """Minimal terminal chatbot using ChatterBot"""
    
    def __init__(self):
        # Additional warning suppression
        import logging
        logging.getLogger('sqlalchemy').setLevel(logging.ERROR)
        logging.getLogger('chatterbot').setLevel(logging.ERROR)
        
        # Create the chatbot instance
        self.chatbot = ChatBot(
            'TerminalBot',
            storage_adapter='chatterbot.storage.SQLStorageAdapter',
            database_uri='sqlite:///database.sqlite3',
            logic_adapters=[
                'chatterbot.logic.MathematicalEvaluation',
                'chatterbot.logic.TimeLogicAdapter',
                'chatterbot.logic.BestMatch',
            ]
        )
        
    def train_from_file(self, filename):
        """Train from external text file"""
        try:
            with open(filename, 'r', encoding='utf-8') as file:
                content = file.read().strip()
                # Split by double newlines to separate conversations
                conversations = content.split('\n\n')
                
                trainer = ListTrainer(self.chatbot)
                for conversation in conversations:
                    lines = [line.strip() for line in conversation.split('\n') if line.strip()]
                    if len(lines) >= 2:  # Need at least question and answer
                        trainer.train(lines)
                
                print(f"✓ Trained from {filename} ({len(conversations)} conversation blocks)")
        except FileNotFoundError:
            print(f"Warning: File {filename} not found")
        except Exception as e:
            print(f"Warning: Could not train from {filename}: {e}")

    def train_bot(self):
        """Train the bot with corpus data and custom conversations"""
        print("Training the chatbot... This may take a few minutes.")
        
        # Train with English corpus
        trainer = ChatterBotCorpusTrainer(self.chatbot)
        try:
            trainer.train("chatterbot.corpus.english")
            print("✓ Trained with English corpus")
        except Exception as e:
            print(f"Warning: Could not train with English corpus: {e}")
        
        # Train with custom conversations
        custom_trainer = ListTrainer(self.chatbot)
        custom_conversations = [
            # Basic greetings
            "Hello", "Hi there! How can I help you today?",
            "Hi", "Hello! Nice to meet you!",
            "Good morning", "Good morning! How are you today?",
            "Good evening", "Good evening! How has your day been?",
            
            # Personal questions
            "How are you?", "I'm doing well, thank you for asking!",
            "What's your name?", "I'm TerminalBot, your friendly chatbot assistant!",
            "Who are you?", "I'm an AI chatbot designed to have conversations with you!",
            "Are you human?", "No, I'm an artificial intelligence created to chat with people.",
            
            # Capabilities
            "What can you do?", "I can chat with you, answer questions, help with math, and tell you the time!",
            "Can you help me?", "Of course! I'm here to help. What do you need assistance with?",
            "What do you know?", "I know quite a bit! Ask me about various topics and I'll do my best to help.",
            
            # Fun interactions
            "Tell me a joke", "Why don't scientists trust atoms? Because they make up everything!",
            "Another joke", "Why did the scarecrow win an award? Because he was outstanding in his field!",
            "Make me laugh", "What do you call a fake noodle? An impasta!",
            "Tell me something funny", "I told my wife she was drawing her eyebrows too high. She looked surprised!",
            
            # Weather and time
            "What's the weather like?", "I don't have access to weather data, but I hope it's nice where you are!",
            "What time is it?", "I can tell you the current time if you ask me for it!",
            
            # Feelings and emotions
            "I'm sad", "I'm sorry to hear that. Would you like to talk about what's bothering you?",
            "I'm happy", "That's wonderful! I'm glad you're feeling good today.",
            "I'm bored", "Let's chat! We could talk about your hobbies, tell jokes, or discuss interesting topics.",
            "I'm tired", "Maybe you should get some rest. Take care of yourself!",
            
            # Learning and knowledge
            "Teach me something", "Here's something interesting: Honey never spoils! Archaeologists have found edible honey in ancient Egyptian tombs.",
            "Tell me a fact", "Did you know that octopuses have three hearts and blue blood?",
            "What's interesting?", "The human brain contains approximately 86 billion neurons!",
            
            # Gratitude and farewells
            "Thank you", "You're welcome! Happy to help!",
            "Thanks", "No problem! Anytime!",
            "Goodbye", "Goodbye! It was nice chatting with you!",
            "Bye", "See you later! Have a great day!",
            "See you later", "Until next time! Take care!",
            
            # Help and support
            "Help", "I'm here to chat with you! Ask me anything or just have a conversation.",
            "I need help", "I'm here for you! What kind of help do you need?",
            "Can you assist me?", "Absolutely! I'll do my best to help you with whatever you need.",
        ]
        
        try:
            custom_trainer.train(custom_conversations)
            print("✓ Trained with custom conversations")
        except Exception as e:
            print(f"Warning: Could not train with custom conversations: {e}")
        
        print("Training complete!")
        
        # Train from external files if they exist
        external_files = ['basic_qa.txt', 'general_knowledge.txt', 'common_questions.txt']
        for filename in external_files:
            if os.path.exists(filename):
                self.train_from_file(filename)
    
    def get_response(self, user_input):
        """Get response from the chatbot"""
        try:
            response = self.chatbot.get_response(user_input)
            return str(response)
        except Exception as e:
            return f"Sorry, I encountered an error: {str(e)}"
    
    def clear_training_data(self):
        """Clear the bot's training data"""
        try:
            self.chatbot.storage.drop()
            print("Training data cleared successfully!")
        except Exception as e:
            print(f"Error clearing training data: {e}")

    
    def chat_loop(self):
        """Main chat loop"""
        print("Chat session started!")
        print("Type 'exit' to end the session.")
        print("-" * 60)
        
        while True:
            try:
                # Get user input
                user_input = input('\n You: ').strip()
                
                if not user_input:
                    continue
                
                # Check for exit commands
                if user_input.lower() in ['quit', 'exit', 'bye', 'goodbye']:
                    print('\n Goodbye! Thanks for chatting!')
                    break
                
                # Check for clear command
                if user_input.lower() == 'clear':
                    os.system('clear' if os.name == 'posix' else 'cls')
                    print('TerminalBot Chat - Screen Cleared')
                    print("-" * 60)
                    continue
                
                # Get bot response
                print('🤖 Bot: ', end='')
                sys.stdout.flush()
                response = self.get_response(user_input)
                print(response)
                
            except KeyboardInterrupt:
                print('\n\nChat interrupted. Goodbye!')
                break
            except EOFError:
                print('\n\n Chat ended. Goodbye!')
                break
            except Exception as e:
                print(f'\n An error occurred: {str(e)}')
                continue

    def run(self, args):
        """Main entry point"""
        print("=" * 60)
        print("Welcome to TerminalBot Chat!")
        print("=" * 60)
        
        # Handle clear training option
        if args.clear:
            print('Clearing training data...')
            self.clear_training_data()
            return
        
        # Handle training option
        if args.train:
            self.train_bot()
            print('Training completed!')
        
        # Start chat loop
        self.chat_loop()


#This is the main function that is called when the script is run
def main():
    """Command line interface"""
    parser = argparse.ArgumentParser(description='TerminalBot - A minimal terminal chatbot')
    parser.add_argument('--train', action='store_true', 
                       help='Train the chatbot before starting the chat session')
    parser.add_argument('--clear', action='store_true',
                       help='Clear the chatbot training data')
    
    args = parser.parse_args()
    
    # Create and run the bot
    bot = TerminalBot()
    bot.run(args)


# Entry point
if __name__ == '__main__':
    main()
