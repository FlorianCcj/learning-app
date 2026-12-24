from learning_app_api.auth.session import now
from learning_app_api.config import Settings
from learning_app_api.services.context import Context
from learning_app_api.services.deadlines import process_deadlines

print(process_deadlines(Context.open(Settings()), now=now()))
