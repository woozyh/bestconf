#!/usr/bin/python3.12.3


from sys        import executable as python
from importlib  import import_module
from subprocess import check_call
from os         import (
    path,
    getcwd,
    makedirs,
)
from utils      import (
    yml,
    conf,
)
from argparse   import (
    Namespace,
    ArgumentError,
    ArgumentParser,
)


class Setup(object):

    """
    Setting up environment and requirements.
    """

    def __init__(self, args: Namespace) -> None:
        """
        Initializing Setup class.

        :param args: argument namespace.
        :return:
        """

        try:

            if args.usernames and args.passwords:
                self.args: Namespace = args
                self.setLoginCredentials(args.usernames, args.passwords)
                self.setConfigsPath(args.usernames)

            else:
                raise Exception("Error, username and password can not be empty!!!")

        except Exception as er:
            print(er)
            exit(1)

    def checkPath(self, _path: str) -> bool:
        """
        Checking whether a path like _path exists or not.

        :param _path: path which must be check.
        :return: True or Flase.
        """

        return True if path.exists(_path) else False

    def setLoginCredentials(self, usernames: list[str], passwords: list[str]) -> None:
        """
        Setting login credentials.

        :param usernames: list of usernames.
        :param passwords: list of passwords.
        :return:
        """

        for username, password in zip(usernames, passwords):
            conf.YAML_CONF["LOGIN"].append([username, password])

    def setSubDirs(self, _path: str, subDirs: list[str]) -> None:
        """Making subDirs under the specified username dir.

        :param _path: the path which subDirs need to be created.
        :param subDirs: directories which must be built.
        :return:
        """

        for _dir in subDirs:
            makedirs(path.join(_path, _dir), exist_ok=True)

    def setConfigsPath(self, usernames: list[str]) -> None:
        """Setting config paths.

        :param usernames: usernames of users.
        :return:
        """

        subDirs: list[str] = ["android", "linux", "backup", "udp-all", "tcp-all"]
        
        for username in usernames:
            configsPath: str = path.join(getcwd(), "configs", username)
            conf.YAML_CONF["PATH"]["configs"].append({username: configsPath})
            self.setSubDirs(configsPath, subDirs)
            
    def setupYaml(self,) -> bool:
        """
        Setting up configuration yaml file.

        :param:
        :retunr: True or Flase.
        """

        envPath: str = path.join(getcwd(), self.args.yamlcfg)

        try:

            if self.checkPath(envPath):
                conf.YAML_CONF["PATH"]["environment"] = envPath
                yml.writeConf(conf.YAML_CONF)

            else:
                raise Exception(f"Error on configuration file path -> {envPath}")

        except Exception as er:
            print(er)
            return False
            
        return True

    def extarctReq(self, _path) -> list[str]:
        """
        Extracting requirements from file line by line.

        :param _path: requirements file path.
        :return: list of required packages.
        """

        result: list[str] = []

        with open(_path, "r") as req:
            while True:

                try:
                    result.append(next(req).strip().split("=")[0])

                except StopIteration:
                    break

        return result

    def setupRequirements(self,) -> bool:
        """
        Checking depency packages listed under requirements.txt.

        :param:
        :return: True or False
        """

        requiermentsPath: str = path.join(getcwd(), self.args.requierments)

        try:

            if self.checkPath(requiermentsPath):
                notInstalled: list[str] = []
                reqs: list[str] = self.extarctReq(requiermentsPath)

                for req in reqs:

                    try:
                        import_module(req)

                    except ModuleNotFoundError:
                        notInstalled.append(reqs)
                        continue

                if notInstalled:
                    print(f"Not installed -> {notInstalled}. \nTrying to install them:\n")

                    for module in notInstalled:
                        check_call([python, "-m", "pip", "install", module[0]])

                else:
                    print("All needed modules installed.")

            else:
                raise Exception(f"Error on requirements file path -> {requierments}")

        except Exception as er:
            print(er)

            return False

        return True


if __name__ == "__main__":

    parser: ArgumentParser = ArgumentParser()

    parser.add_argument("-u", "--usernames", help="username for login.", nargs="+", default="")
    parser.add_argument("-p", "--passwords", help="password for login.", nargs="+", default="")
    parser.add_argument("-y", "--yamlcfg", help="yaml configuration file path.", default="cfg.yaml")
    parser.add_argument("-r", "--requierments", help="requierments.txt file path.", default="requierments.txt")

    try:
        args: Namespace = parser.parse_args()
        setup: Setup    = Setup(args)

        setup.setupYaml()
        setup.setupRequirements()
        
    except ArgumentError as er:
        print(f"Error on argument parsing -> {er}.")
        exit(1)

