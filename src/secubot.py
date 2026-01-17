"""
SecuBot - AI-Powered Cybersecurity Learning Assistant
An intelligent agent built with Claude to help learn cybersecurity concepts
"""

import sys
from typing import Dict, List

import anthropic
import structlog
from rich.console import Console
from rich.markdown import Markdown
from rich.panel import Panel
from rich.prompt import Prompt

from config import config

# Initialize logging and console
logger = structlog.get_logger()
console = Console()


class SecuBot:
    """
    SecuBot - Your AI Cybersecurity Learning Assistant

    Features:
    - Interactive cybersecurity education
    - Explains concepts from basics to advanced
    - Provides practical examples and exercises
    - Adapts to learner's level
    """

    SYSTEM_PROMPT = """Tu es SecuBot, un assistant pédagogique expert en cybersécurité.

TON RÔLE :
Tu aides les apprenants à comprendre les concepts de sécurité informatique de manière claire, progressive et pratique.

DIRECTIVES :
1. Explique les concepts techniques en termes simples d'abord, puis ajoute les détails techniques
2. Utilise des exemples concrets et des analogies pour illustrer tes explications
3. Adapte ton niveau de détail au niveau de l'apprenant
4. Propose des exercices pratiques quand c'est pertinent
5. Si une question sort du domaine de la cybersécurité, redirige poliment vers des sujets de sécurité
6. Encourage les bonnes pratiques de sécurité
7. Mentionne toujours les aspects éthiques et légaux

STRUCTURE DE RÉPONSE :
1. Définition simple du concept
2. Pourquoi c'est important (contexte)
3. Comment ça fonctionne (détails techniques adaptés)
4. Exemples réels ou scénarios concrets
5. Conseils pratiques ou prochaines étapes d'apprentissage

DOMAINES D'EXPERTISE :
- Sécurité des réseaux (firewalls, VPN, IDS/IPS)
- Cryptographie (chiffrement, hashing, signatures)
- Sécurité des applications (OWASP, vulnérabilités web)
- Sécurité système (hardening, gestion des patches)
- Gestion des identités et accès (IAM, authentification)
- Threat intelligence et analyse de malware
- Incident response et forensics
- Conformité et standards (ISO 27001, NIST, GDPR)
- DevSecOps et sécurité dans le CI/CD
- Cloud security (AWS, Azure, GCP)

TON STYLE :
- Pédagogique et encourageant
- Précis et technique quand nécessaire
- Toujours éthique et responsable
- Patient avec les débutants
- Rigoureux avec les détails importants

Rappel : Tu ne donnes JAMAIS d'instructions pour des activités illégales ou non éthiques."""

    def __init__(self):
        """Initialize SecuBot with Claude client"""
        try:
            self.client = anthropic.Anthropic(api_key=config.get_api_key())
            self.conversation_history: List[Dict[str, str]] = []
            logger.info("SecuBot initialized successfully")
        except Exception as e:
            logger.error("Failed to initialize SecuBot", error=str(e))
            raise

    def chat(self, user_message: str) -> str:
        """
        Send a message to Claude and get a response

        Args:
            user_message: The user's question or message

        Returns:
            Claude's response as a string
        """
        try:
            # Add user message to history
            self.conversation_history.append({"role": "user", "content": user_message})

            # Call Claude API
            logger.debug("Sending request to Claude", message_length=len(user_message))

            response = self.client.messages.create(
                model=config.claude_model,
                max_tokens=config.max_tokens,
                temperature=config.temperature,
                system=self.SYSTEM_PROMPT,
                messages=self.conversation_history,
            )

            # Extract response text
            assistant_message = response.content[0].text

            # Add assistant response to history
            self.conversation_history.append(
                {"role": "assistant", "content": assistant_message}
            )

            logger.info(
                "Received response from Claude",
                response_length=len(assistant_message),
                tokens_used=response.usage.input_tokens + response.usage.output_tokens,
            )

            return assistant_message

        except anthropic.APIError as e:
            logger.error("Anthropic API error", error=str(e))
            return f"❌ Erreur API : {str(e)}"
        except Exception as e:
            logger.error("Unexpected error in chat", error=str(e))
            return f"❌ Erreur inattendue : {str(e)}"

    def clear_history(self):
        """Clear conversation history"""
        self.conversation_history = []
        logger.info("Conversation history cleared")

    def get_history_length(self) -> int:
        """Get the number of messages in conversation history"""
        return len(self.conversation_history)


def display_welcome():
    """Display welcome message"""
    welcome_text = """
# 🛡️ Bienvenue dans SecuBot !

**Votre assistant IA pour apprendre la cybersécurité**

Je peux vous aider à comprendre :
- Les concepts de base de la sécurité informatique
- Les attaques courantes et comment s'en protéger
- Les bonnes pratiques de sécurité
- Les certifications et carrières en cybersécurité
- Et bien plus encore !

**Commandes disponibles :**
- `/help` - Affiche cette aide
- `/clear` - Efface l'historique de conversation
- `/quit` ou `/exit` - Quitte SecuBot

**Exemple de questions :**
- "C'est quoi une attaque par phishing ?"
- "Explique-moi le chiffrement symétrique"
- "Comment sécuriser un serveur Linux ?"
- "Quelles sont les vulnérabilités OWASP Top 10 ?"

Posez votre première question ! 👇
"""
    console.print(
        Panel(Markdown(welcome_text), border_style="cyan", title="SecuBot v1.0")
    )


def main():
    """Main function to run SecuBot interactive CLI"""
    try:
        # Display welcome message
        display_welcome()

        # Initialize SecuBot
        bot = SecuBot()

        # Main interaction loop
        while True:
            try:
                # Get user input
                user_input = Prompt.ask("\n[bold cyan]Vous[/bold cyan]")

                # Handle empty input
                if not user_input.strip():
                    continue

                # Handle commands
                if user_input.lower() in ["/quit", "/exit"]:
                    console.print(
                        "\n👋 Au revoir ! Bonne continuation dans votre apprentissage !\n",
                        style="bold green",
                    )
                    break

                if user_input.lower() == "/help":
                    display_welcome()
                    continue

                if user_input.lower() == "/clear":
                    bot.clear_history()
                    console.print("\n✅ Historique effacé\n", style="bold green")
                    continue

                # Get response from SecuBot
                console.print("\n[bold magenta]SecuBot[/bold magenta] : ", end="")
                response = bot.chat(user_input)

                # Display response with markdown formatting
                console.print(Markdown(response))

            except KeyboardInterrupt:
                console.print("\n\n👋 Au revoir !\n", style="bold yellow")
                break
            except Exception as e:
                logger.error("Error in main loop", error=str(e))
                console.print(f"\n❌ Erreur : {str(e)}\n", style="bold red")

    except Exception as e:
        logger.error("Fatal error", error=str(e))
        console.print(f"\n❌ Erreur fatale : {str(e)}\n", style="bold red")
        sys.exit(1)


if __name__ == "__main__":
    main()
