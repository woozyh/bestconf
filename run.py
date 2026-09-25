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

    def browserRun(self,) -> None:
        """
        Running browser to get config files.

        :param:
        :return:
        """

        loginCredentials: dict = self.getLoginCredentials()

        optionsWithProxy = browser.Options("firefox", self.proxy, "socks", 5, "/home/woozy/mine/bestconf/configs")
        # optionsWithoutProxy = browser.Options("firefox", "/home/woozy/mine/bestconf/configs")

        broser = browser.Driver(optionsWithProxy)

        broser.login(loginCredentials["username"], loginCredentials["password"])
        
        broser.getConfig("linux", "0")
        broser.findCredentials()

        yml.updateConf(self.yamlPath, "CREDENTIALS", {"username": broser.getCredentials.username, "password": broser.getCredentials.password})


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
