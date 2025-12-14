sorted_score = [{"name":"m34r1k","score":61},{"name":"Hajun","score":23},{"name":"adfsh","score":123},{"name":"awdf","score":999},{"name":"qwerty","score":1}]
username,user_score = input().split(",")
user_score = int(user_score)
for i in sorted_score:
    if username == i["name"]:
        if user_score > i["score"]:
            i["score"] = user_score
            
print(sorted_score)