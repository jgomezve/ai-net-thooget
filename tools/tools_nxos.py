from langchain.tools import tool
import os
from unicon import Connection
from dotenv import load_dotenv
from utils.agent_logger import logger
from unicon.core.errors import SubCommandFailure, ConnectionError


load_dotenv()


class NxosClient():

    def __init__(self):
        self.username = os.getenv("NXOS_USERNAME")
        self.password = os.getenv("NXOS_PASSWORD")
        self.host_ip = os.getenv("NXOS_IP")
        self.ssh_port = 22
        self.timeout = 60
        self._start_session()

    def _start_session(self):
        connection = Connection(hostname=self.host_ip, start=[f'ssh -o StrictHostKeyChecking=no -o UserKnownHostsFile=/dev/null -o HostKeyAlgorithms=+ssh-rsa {self.host_ip} -p {self.ssh_port}'],
                                credentials={'default': {'username': self.username, 'password': self.password}},
                                os='nxos', learn_hostname=True,
                                init_config_commands=[], log_stdout=False,
                                connection_timeout=self.timeout)
        try:
            connection.connect()
        except ConnectionError:
            pass
        self.connection = connection

    def execute_command(self, command):

        try:
            return self.connection.execute(command)
        except SubCommandFailure as exception:
            return f"Command {command} invalid. Error: {exception}"
        except ConnectionError as exception:
            return f"Connection Error {exception}"


nxos_client = NxosClient()


@tool("execute_show_command")
def execute_show_command(command: str):
    """
    Execute any show command on a Nexus 9000 switch

    Args:
        command (str): NXOS `show` command

    Returns:
        str: output of NXOS `show` command
    """
    logger.info(f"[tools - execute_show_command]\tCommand: {command}")
    return nxos_client.execute_command(command)
