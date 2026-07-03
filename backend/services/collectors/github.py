import httpx
from .base import BaseCollector


class GitHubCollector(BaseCollector):
    name = "GitHub"

    async def collect(self, username: str):
        url = f"https://api.github.com/users/{username}"

        async with httpx.AsyncClient(timeout=15) as client:
            response = await client.get(url)

        if response.status_code == 404:
            return {
                "success": False,
                "platform": "GitHub",
                "message": "User not found"
            }

        if response.status_code != 200:
            return {
                "success": False,
                "platform": "GitHub",
                "message": f"GitHub API returned {response.status_code}"
            }

        data = response.json()

        return {
            "success": True,
            "platform": "GitHub",
            "username": data.get("login"),
            "name": data.get("name"),
            "bio": data.get("bio"),
            "company": data.get("company"),
            "location": data.get("location"),
            "blog": data.get("blog"),
            "followers": data.get("followers"),
            "following": data.get("following"),
            "public_repos": data.get("public_repos"),
            "avatar_url": data.get("avatar_url"),
            "profile_url": data.get("html_url"),
            "created_at": data.get("created_at")
        }