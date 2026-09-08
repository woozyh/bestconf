#!/usr/bin/python3.12.3

from time                                    import sleep
from findElement                             import FindElement
from selenium.webdriver.support.ui           import WebDriverWait
from selenium.webdriver.remote.webelement    import WebElement
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver                      import (
    Chrome,
    Firefox,
)


class GetConf(object):


    def __init__(self, platform: str, cType: str) -> None:
        """
        Initializing GetConf class.
        """

        try:
            if platform and cType:
                self.cType: str = cType
                self.platform: str = platform

                self.findElement = FindElement()

        except Exception as er:
            print(er)

    def choosePlatform(self, driver: Firefox | Chrome) -> bool:
        """
        Choosing platform of configs.

        :param driver: driver which currently running.
        :return: True or False.
        """

        try:

            sleep(20)
            
            platformId: str = "platform" + "-" + self.platform.capitalize()

            if self.findElement.findPlatformInput(driver, platformId):
                driver.implicitly_wait(20)
                print("choosing platform")
                sleep(5)
                ActionChains(driver).move_to_element(self.findElement.currentElement).click(self.findElement.currentElement).perform()

                return True

        except Exception as er:
            print(er)
            print("kir2")
            return False

    def chooseConfigType(self, driver: Firefox | Chrome) -> bool:
        """
        Choosing type of configs.

        :param driver: driver which currently running.
        :return: True or False.
        """

        try:

            configTypeId: str = "protocol-radio_" + self.cType
            
            if self.findElement.findPlatformInput(driver, configTypeId):
                driver.implicitly_wait(10)
                sleep(5)
                ActionChains(driver).move_to_element(self.findElement.currentElement).click(self.findElement.currentElement).perform()

                return True

        except Exception as er:
            print(er)
            return False

    def downloadConfigs(self, driver: WebDriverWait) -> bool:
        """
        Downloading configs.

        :param:
        :return: True or False.
        """

        text = "Download"

        try:
            if self.findElement.findDownloadButtons(driver):
                for element in self.findElement.currentElement:
                    if element.text.strip() == text:
                        print("kos")
                        element.click()

                return True

        except Exception as er:
            print(er)
            return False
        
