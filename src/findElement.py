#!/usr/bin/python3.12.3


from selenium.webdriver.support           import expected_conditions
from selenium.webdriver.common.by         import By
from selenium.webdriver.support.ui        import WebDriverWait
from selenium.webdriver.remote.webelement import WebElement
from selenium.webdriver                   import (
    Chrome,
    Firefox,
)


class FindElement(object):

    """
    Finding elements for each application.
    """
    
    def __init__(self,) -> None:
        """
        Initializing FindElement class.

        :param:
        :return:
        """

        self.currentElement: WebElement = None

    def findSubmitButton(self, driver: WebDriverWait, _type: str="submit") -> bool:
        """
        Finding submit button to pass username phase by css selector.

        :param driver: driver which currently running.
        :param _type: value of type attribute.
        :return: True or Flase
        """

        try:
            self.currentElement = driver.until(expected_conditions.element_to_be_clickable((By.CSS_SELECTOR, f"[type='{_type}']")))

        except Exception:
            self.currentElement = None

        return True if self.currentElement else False

    def findUsernameForum(self, driver: WebDriverWait, _id: str="username") -> bool:
        """
        Finding forum of username.

        :param driver: driver which currently running.
        :param _id: element unique identifier.
        :return: True or False.
        """

        try:
            self.currentElement = driver.until(expected_conditions.presence_of_element_located((By.ID, _id)))

        except Exception:
            self.currentElement = None

        return True if self.currentElement else False

    def findPasswordForum(self, driver: WebDriverWait, _id: str="password") -> bool:
        """
        Finding forum of password.

        :param driver: driver which currently running.
        :return: True or False.
        """

        try:
            self.currentElement = driver.until(expected_conditions.presence_of_element_located((By.ID, _id)))

        except Exception:
            self.currentElement = None

        return True if self.currentElement else False

    def findPlatformInput(self, driver: Firefox | Chrome, pId: str) -> bool:
        """
        Finding input radio button platform.

        :param pId: platform id attribute value.
        :return: True or False.
        """

        try:
            self.currentElement = driver.find_element(By.ID, pId)
            
        except Exception as er:
            print("kir")
            print(er)
            self.currentElement = None

        return True if self.currentElement else False

    def findConfigType(self, driver: Firefox | Chrome, cId: str) -> bool:
        """
        Finding input radio button of config type.

        :param cId: config type id attribute value.
        :return: True or False.
        """

        try:
            self.currentElement = driver.find_element(By.ID, cId)

        except Exception:
            print("kirkir")
            self.currentElement = None

        return True if self.currentElement else False

    def findDownloadButtons(self, driver: Firefox | Chrome) -> bool:
        """
        Finding download buttons.

        :param driver: driver which currently running.
        :return: True or False.
        """

        try:
            self.currentElement = driver.find_elements(By.TAG_NAME, "button")

        except Exception:
            self.currentElement = None

        return True if self.currentElement else False

    def showCredentials(self, driver: Firefox | Chrome, title: str="Show") -> bool:
        """
        Showing credentials.

        :param driver: driver which currently running.
        :param title: value of title attribute.
        :return: True or False.
        """

        try:
            self.currentElement = driver.find_element(By.CSS_SELECTOR, f"[title='{title}']")

        except Exception:
            self.currentElement = None

        return True if self.currentElement else False

    def findCredentials(self, driver: Firefox | Chrome, tName: str="code") -> bool:
        """
        Finding username from credentials.

        :param driver: driver which currently running.
        :return: True or Flase.
        """

        try:
            self.currentElement = driver.find_elements(By.TAG_NAME, tName)

        except Exception:
            self.currentElement = None

        return True if self.currentElement else False

