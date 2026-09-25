#!/usr/bin/python3.12.3

from os   import path
from yaml import (
    dump,
    safe_load,
)


def writeConf(conf: dict) -> None:
    """
    Writing configuration parameters to environment.yaml.

    :param conf: dictionary containing the configuration parameters.
    :return: specifying that the operation done right or not.
    """

    envPath: str = conf["PATH"]["environment"]

    try:

        if path.exists(envPath):

            with open(envPath, "w") as yml:
                dump(conf, yml)

        else:
            raise Exception(f"There is no environment.yaml in this dir({envPath})")

    except Exception as er:
        print(er)

def readConf(envPath: str, aspect: str, name: str="") -> dict:
    """
    Reading configs from yaml file.

    :param envPath: yaml file path.
    :param aspect: aspect of config.
    :param name: name of parameter.
    :return: dictionary containing parameters.
    """

    try:
        if path.exists(envPath):
            with open(envPath, "r") as yml:

                if name:
                    result = safe_load(yml)[aspect][name]
                else:
                    result = safe_load(yml)[aspect]

                return result
        else:
            raise Exception(f"There is not any yaml file in this path ({envPath})")

    except Exception as er:
        print(er)
        exit()

def updateConf(envPath: str, aspect: str, value: any, name: str="") -> None:
    """
    Updating configs in yaml file.

    :param envPath: yaml file path.
    :param aspect: aspect of config.
    :param name: name of parameter.
    :param value: new value for that parameter.
    :return:
    """

    content: dict[str, any] = {}

    try:
        if path.exists(envPath):
            with open(envPath, "r") as yml:

                if name:
                    content = safe_load(yml)[aspect][name]
                    content[aspect][name] = value

                else:
                    content = safe_load(yml)[aspect]
                    content[aspect] = value


            with open(envPath, "w") as yml:
                dump(content, yml)

        else:
            raise Exception(f"There is not any yaml file in this path ({envPath})")

    except Exception as er:
        print(er)
        exit()
