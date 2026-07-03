import re
import json


def analyze_socmint(content):


    result = {

        "username": None,

        "platform": "Unknown",

        "text": "",

        "mentions": [],

        "hashtags": []

    }



    try:

        data=json.loads(content)


        result["username"]=data.get(
            "user",
            None
        )


        result["platform"]=data.get(
            "platform",
            "Unknown"
        )


        result["text"]=data.get(
            "text",
            ""
        )


        result["mentions"]=data.get(
            "mentions",
            []
        )


        result["hashtags"]=data.get(
            "hashtags",
            []
        )


        return result


    except:


        pass





    # normal txt file


    result["text"]=content



    result["mentions"]=re.findall(
        r"@\w+",
        content
    )


    result["hashtags"]=re.findall(
        r"#\w+",
        content
    )


    return result