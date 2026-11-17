#!/usr/bin/python3.12.3


from utils import yml
from src   import (
    proxy,
    browser,
)
from argparse    import (
    Namespace,
    ArgumentError,
    ArgumentParser,
)
from os          import (
    path,
    getcwd,
)


class Run(object):

    """
    Running application.
    """
    
    def __init__(self, args: Namespace) -> None:
        """
        Initializing Run class.

        :param args: arguments namespace.
        :return:
        """

        try:

            if args.yamlcfg:
                self.proxy: str = args.proxy
                self.yamlPath: str = path.join(getcwd(), args.yamlcfg)

            else:
                raise Exception("Error, configuration file is not specified.")

        except Exception as er:
            print(er)
            exit(1)

    def getLoginCredentials(self,) -> dict:
        """
        Getting login credentials.

        :param:
        :return: dict object containing username and password.
        """

        return yml.readConf(self.yamlPath, "LOGIN")

    def getConfigsPath(self,) -> str:
        """
        Getting configs stored dir.

        :param:
        :return: string object containing dir path.
        """

        return yml.readConf(self.yamlPath, "PATH", "configs")

    def updateCredentials(self, username: str, credential: list[str, str]) -> dict:
        """
        Updating credentials of user.

        :param username: username of user.
        :param credential: credential of user.
        :return:
        """

        oldCred: dict = yml.readConf(self.yamlPath, "CREDENTIALS")
        oldCred.update([("username", credential)])

        return oldCred

    def browserRun(self,) -> None:
        """
        Running browser to get config files.

        :param:
        :return:
        """

        configsPath: str = self.getConfigsPath()
        loginCredentials: list[list[str, str]] = self.getLoginCredentials()

        if self.proxy:
            options = browser.Options("firefox", self.proxy, "socks", 5, configsPath)
        else:
            options = browser.Options("firefox", self.proxy, configsPath)

        broser = browser.Driver(options)
        
        for username, password in loginCredentials:
            print("start login")
            broser.login(username, password)
            print("end login")
            broser.getConfig("linux", "0")
            broser.findCredentials()

            newCredential: dict = self.updateCredentials(username, [broser.findCredentials.username, broser.findCredentials.password])
            yml.updateConf(self.yamlPath, "CREDENTIALS", newCredential)


if __name__ == "__main__":

    parser: ArgumentParser = ArgumentParser()

    parser.add_argument("-p", "--proxy", help="proxy address.", default="")
    parser.add_argument("-y", "--yamlcfg", help="yaml configuration file.")

    try:
        args: Namespace = parser.parse_args()
        run: Run = Run(args)

        run.browserRun()

    except ArgumentError as er:
        print(f"Error on argument parsing -> {er}.")
        exit(1)
