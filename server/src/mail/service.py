from fastapi_mail import ConnectionConfig, MessageType, MessageSchema, FastMail
from src.database.config import settings as Config
from pathlib import Path
from jinja2 import Template

BASE_DIR = Path(__file__).resolve().parent

Mail_Config = ConnectionConfig( 
    MAIL_USERNAME=Config.mail_username,
    MAIL_PASSWORD=Config.mail_password,
    MAIL_FROM=Config.mail_from,
    MAIL_PORT=Config.mail_port,
    MAIL_SERVER=Config.mail_server,
    MAIL_FROM_NAME=Config.mail_from_name,
    MAIL_STARTTLS=True,
    MAIL_SSL_TLS=False,
    USE_CREDENTIALS=True,
    VALIDATE_CERTS=True,
    TEMPLATE_FOLDER=Path(BASE_DIR, "templates"),
)

mail = FastMail(config=Mail_Config)

async def welcome_message(recepients:str):
    path_content = Path(BASE_DIR,"templates",'welcome.html')
    with open(path_content,'r',encoding='utf-8') as r :
        html_content = r.read()
        

    message = MessageSchema(recipients=[recepients],subject='Welcome to Blurz_Book',subtype=MessageType.html ,body=html_content)
    return message

"""notice the data_variables paramater is responsible for replacing the values in the html file like links """
def send_email(recepients: list[str],
                subject:str,
                html_message_path:str,
                data_variables:dict | None = None
                ): 
    
    path_content = Path(BASE_DIR, "templates", html_message_path)
    
    with open(path_content, 'r', encoding='utf-8') as r:
        html_template = r.read()
    

    template = Template(html_template)
    html_content = template.render(**data_variables)
    
    message = MessageSchema(
        recipients=recepients,
        subject=subject,
        subtype=MessageType.html,
        body=html_content,
    )
    
    return message


