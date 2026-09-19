#!/usr/bin/python3.12.3


from os                            import path
from time                          import sleep
from login                         import Login
from proxy                         import ConProxy
from getConf                       import GetConf
from getCredentials                import GetCredentials
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver            import (
    Chrome,
    Firefox,
    ChromeOptions,
    FirefoxOptions,
)


class Options(object):

    """
    Options class to setup pre needed options of drivers.
    """

    def __init__(
            self,
            dName: str,
            proxy: str="",
            pType: str="",
            pVersion: int=5,
            downloadPath: str="",
        ) -> None:
        """
        Initializing Options class to configure options.

        :param dName: driver name ['chrome', 'firefox'].
        :param proxy: proxy in host:port format.
        :param pType: type of proxy ['socks', 'http'].
        :param pVersion: proxy version for socks proxy.
        :return:
        """
        
        try:

            if proxy:
                proxy = ConProxy(proxy, pType, pVersion)

                if proxy.proxy:
                    self.proxy = proxy.proxy

                else:
                    raise Exception(f"Error while testing proxy, your proxy is not available")
            else:
                self.proxy = None

            match dName:

                case "chrome":
                    self.options = ChromeOptions()
                    self.chromeSetup(downloadPath)
                    
                case "firefox":
                    self.options = FirefoxOptions()
                    self.firefoxSetup(downloadPath)

        except Exception as er:
            print(f"Error While initializing -> {er}.")

    def chromeSetup(self, downloadPath: str) -> None:
        """
        Setting up chrome driver options.

        :param:
        :return:
        """

        arguments = [
            "--no-sandbox","--headless",
            "--disable-gpu", "--ignore-certificate-errors",
        ]

        if self.proxy:
            arguments.append("--proxy-server=socks5://localhost:9050")

        for arg in arguments:
            self.options.add_argument(arg)

        self.platform_name = "chrome"

    def firefoxSetup(self, downloadPath: str) -> None:
        """
        Setting up firefox driver options.

        :param downloadPath: path to download configs.
        :return:
        """

        arguments = ["--headless", "--no-sandbox", "--disable-gpu"]

        if self.proxy:
            self.options.proxy = self.proxy

        for arg in arguments:
            self.options.add_argument(arg)

        self.platform_name = "firefox"
        self.options.set_preference("browser.download.folderList", 2)
        self.options.set_preference("browser.download.dir", downloadPath)
        self.options.set_preference("browser.download.useDownloadDir", True)

        print("firefox setup completed.")

class Driver(object):

    """
    Selenium driver to login and get the configuration files.
    """

    URLS: dict[str, str] = {
        "main": "https://protonvpn.com",
        "login": "https://account.protonvpn.com/login",
        "config": "https://account.protonvpn.com/downloads#openvpn-configuration-files",
        "credentials": "https://account.protonvpn.com/account-password#openvpn",
    }

    def __init__(self, options: Options) -> None:
        """
        Initializing Driver class to build a browser setup.

        :param options: driver name.
        :return:
        """

        try:

            self.driver: Firefox | Chrome = Firefox(options.options) if options.platform_name == "firefox" else Chrome(options.options)
            self.wait: WebDriverWait = WebDriverWait(self.driver, 20)

            self.driver.get(self.URLS.get("main"))
            
        except Exception as er:
            print(f"Error while creating Driver -> {er}.")

    def login(self, username: str, password: str) -> None:
        """
        Login to protonvpn account.

        :param username: simply its user name.
        :param password: password of user.
        :return:
        """

        try:

            self.driver.get(self.URLS.get("login"))

            login: Login = Login(username, password)

            if login.submitUsername(self.wait):
                if login.submitPassword(self.wait):

                    self.cookies: list = self.driver.get_cookies()

                else:
                    raise Exception("Error while login on password submit.")
            else:
                raise Exception("Error while login on username submit.")

        except Exception as er:
            print(f"Error while login -> {er}")

    def getConfig(self, platform: str, cType: str) -> None:
        """
        Getting config files from protonvpn.

        :param platform: ['Linux', 'Windows', 'Android'].
        :param cType: config type ['udp', 'tcp'].
        :return:
        """

        try:

            self.driver.get(self.URLS.get("config"))

            getConf: GetConf = GetConf(platform, cType)

            if getConf.choosePlatform(self.driver):
                if getConf.chooseConfigType(self.driver):

                    print("Downloading configuration files starts.")
                    getConf.downloadConfigs(self.driver)
                    print("Downloading ends.")

        except Exception as er:
            print(f"Error while getting config -> {er}")

    def findCredentials(self,) -> None:
        """
        Finding and storing credentials which needed for configuration.

        :param ymlCursor: yaml file cursor
        :return:
        """

        try:

            self.driver.get(self.URLS.get("credentials"))
            sleep(20)

            getCredentials: GetCredentials = GetCredentials()

            if getCredentials.findCredentials(self.driver):
                print(f"username: {getCredentials.username}\npassword: {getCredentials.password}")

        except Exception as er:
            print(f"Error while finding credentials -> {er}")


if __name__ == "__main__":

    proxy = "127.0.0.1:9050"
    username = "woozyhh@gmail.com"
    password = "7uhbvgy6%%"

    optionsWithProxy = Options("firefox", proxy, "socks", 5, "/home/woozy/mine/bestconf/configs")
    # optionsWithOutProxy = Options("firefox", "/home/woozy/mine/bestconf/configs")

    browser = Driver(options)

    browser.login(username, password)
    browser.getConfig("linux", "0")

    browser.findCredentials()
    
