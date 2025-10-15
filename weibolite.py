import base64
import hashlib
import json
import os
import uuid as uuid_lib
import requests
from urllib.parse import quote
from Crypto.Cipher import AES
from Crypto.Util.Padding import pad


# --- 核心加密函数，接收一个配置字典  ---
def encrypt_mfp(config):
    KEY = b"7ad95a5ba3fc7464"
    IV = b"0501842de160030c"
    mfp_dict = config
    mfp_bytes = json.dumps(mfp_dict, separators=(',', ':')).encode('utf-8')
    padded_bytes = pad(mfp_bytes, AES.block_size, style='pkcs7')
    cipher = AES.new(KEY, AES.MODE_CBC, IV)
    encrypted_bytes = cipher.encrypt(padded_bytes)
    base64_string_no_breaks = base64.b64encode(encrypted_bytes).decode('utf-8')
    line_length = 72
    lines = [base64_string_no_breaks[i:i + line_length] for i in range(0, len(base64_string_no_breaks), line_length)]
    base64_string_with_breaks = "\n".join(lines) + "\n"
    final_mfp = quote(base64_string_with_breaks, safe='')
    final_mfp = final_mfp + "&version=01&extra="
    return final_mfp



def get_aid(config):
    """"""
    url = "https://login.sina.com.cn/visitor/signin"
    data = encrypt_mfp(config)
    headers = {
        "Content-Type": "application/x-www-form-urlencoded",
        "User-Agent": config['data']['mfp']['ainfo']['ua'],
        "Host": "login.sina.com.cn",
        "Connection": "Keep-Alive",
        "Accept-Encoding": "gzip",
    }
    response = requests.post(url, data="data=" + data, headers=headers)
    response.raise_for_status()  # 请求失败时抛出异常
    aid = response.json()["data"]["aid"]
    print(f"成功获取 aid: {aid}")
    return aid


def receive_smscode(phone, config):
    url = "https://api.weibo.cn/2/account/login_sendcode"
    data = {
        "aid": get_aid(config),
        "phone": phone,
        "lang": "zh_CN",
        "c": "weibofastios",
        "i": "1234567",
        "from": config['data']['from']
    }
    header = {
        "x-sessionid": str(uuid_lib.uuid4()),
        "content-type": "application/x-www-form-urlencoded; charset=UTF-8",
        "accept-encoding": "gzip",
        "user-agent": "okhttp/3.12.1"
    }
    response = requests.post(url, data=data, headers=header)
    print("发送验证码:", response.text)


def send_smscode_get_gsid_and_uid(phone, smscode, config):
    url = "https://api.weibo.cn/2/account/login"
    data = {
        "c": "weibofastios",
        "i": "1234567",
        "aid": get_aid(config),
        "getuser": "1",
        "getocookie": "1",
        "getcookie": "1",
        "phone": phone,
        "smscode": smscode,
        "lang": "zh_CN"
    }
    headers = {
        "x-sessionid": str(uuid_lib.uuid4()),
        "content-type": "application/x-www-form-urlencoded; charset=UTF-8",
        "accept-encoding": "gzip",
        "user-agent": "okhttp/3.12.1"
    }
    response = requests.post(url, data=data, headers=headers)
    print("登录响应:", response.text)
    response_data = response.json()
    gsid = response_data["gsid"]
    uid = response_data["uid"]
    print(f"成功获取 gsid: {gsid}, uid: {uid}")
    return uid, gsid


class Weibo:
    def __init__(self, config):
        """初始化时传入配置"""
        self.config = config
        self.aid = get_aid(config)
        self.session_id = str(uuid_lib.uuid4())  # 为每个实例维护一个会话ID

    def get_s(self, uid, pin="g4c8CKKdwh3LE1mRX7uxyx7AafXUkJsh"):
        """计算 s 参数"""
        from_val = "2599295010"
        source_str = f"{pin}{uid}{from_val}"
        source_hash = hashlib.sha512(source_str.encode('utf-8')).hexdigest()
        index_hash = hashlib.sha512(from_val.encode('utf-8')).hexdigest()

        result_s = []
        index_i2 = 0
        for _ in range(8):
            hex_char_from_index_hash = index_hash[index_i2]
            decimal_value = int(hex_char_from_index_hash, 16)
            index_i2 += decimal_value
            char_from_source_hash = source_hash[index_i2]
            result_s.append(char_from_source_hash)
        return "".join(result_s)

    def ck_login(self, uid, gsid):
        """计用cookie登录"""
        url = "https://api.weibo.cn/2/account/login"
        data = {
            "s": self.get_s(uid),
            "aid": self.aid,
            "gsid": gsid,
            "ua": self.config['data']['mfp']['ainfo']['ua']
        }
        header = {
            "x-sessionid": self.session_id,
            "content-type": "application/x-www-form-urlencoded; charset=UTF-8",
            "user-agent": "okhttp/3.12.1"
        }
        resp = requests.post(url, data=data, headers=header)
        print("ck_login:" + resp.text)

    def set_like(self, id, uid, gsid):
        """模拟点赞"""
        url = "https://api.weibo.cn/2/like/set_like"
        data = {
            "c": "weibofastios",
            "s": self.get_s(uid),
            "gsid": gsid,
            "from": "2599295010",
            "id": id
        }
        headers = {
            "x-sessionid": self.session_id,
            "content-type": "application/x-www-form-urlencoded; charset=UTF-8",
            "user-agent": "okhttp/3.12.1"
        }
        # data = urlencode(data)
        response = requests.post(url, data=data, headers=headers)
        if "errmsg" not in response.text:
            print(f"ID为 {id} 的帖子点赞成功")
            # print("点赞响应内容:", response.text)
        else:
            print(f"ID为 {id} 的帖子点赞失败")
            print("点赞响应内容:", response.text)

    def comment(self, comment_text, id, uid, gsid):
        """模拟评论"""
        url = "https://api.weibo.cn/2/comments/create"
        data = {
            "c": "weibofastios",
            "source": self.config['meta']['appkey'],
            "s": self.get_s(uid),
            "gsid": gsid,
            "from": "2599295010",
            "comment": comment_text,
            "id": id
        }
        header = {
            "User-Agent": "okhttp/3.12.1",
            "Content-Type": "application/x-www-form-urlencoded",
            "x-sessionid": self.session_id,
        }
        response = requests.post(url, data=data, headers=header)
        if "errmsg" not in response.text:
            print(f"对ID为 {id} 的帖子评论成功")
            # print("评论响应内容:", response.text)
        else:
            print(f"对ID为 {id} 的帖子评论失败")
            print("评论响应内容:", response.text)


COOKIE_FILE = 'cookie.json'


def load_cookie_data():
    if os.path.exists(COOKIE_FILE):
        try:
            with open(COOKIE_FILE, 'r', encoding='utf-8') as f:
                return json.load(f)
        except (json.JSONDecodeError, IOError) as e:
            print(f"加载认证数据时发生错误: {e}")
    return {}

def save_cookie_data(uid, gsid):
    with open(COOKIE_FILE, 'w', encoding='utf-8') as f:
        json.dump({'uid': uid, 'gsid': gsid}, f, indent=4)
    print(f"uid和gsid已保存到 {COOKIE_FILE}")


if __name__ == '__main__':
    try:
        with open('config.json', 'r', encoding='utf-8') as f:
            device_config = json.load(f)
    except FileNotFoundError:
        print("错误：未找到 config.json 文件。请根据 config_sample.json 创建一个。本次使用默认指纹'config_sample.json'")
        with open('config_sample.json', 'r', encoding='utf-8') as f:
            device_config = json.load(f)
    except json.JSONDecodeError:
        print("错误：config.json 文件格式不正确。")
        exit(1)

    cookie_data = load_cookie_data()
    uid = cookie_data.get('uid')
    gsid = cookie_data.get('gsid')

    if not uid or not gsid:
        print("未找到有效的本地登录信息，需要通过验证码登录。")
        phone = input("请输入手机号:")
        receive_smscode(phone, device_config)
        smscode = input("请输入验证码:")
        uid, gsid = send_smscode_get_gsid_and_uid(phone, smscode, device_config)
        save_cookie_data(uid, gsid)
    else:
        print(f"已加载本地登录信息: uid={uid}, gsid={gsid}")

    weibo = Weibo(device_config)
    weibo.ck_login(uid, gsid)

    id = input("请输入要点赞、评论的帖子ID(若空则使用默认id测试)：")
    comment =input("请输入要评论的内容(若空则默认不评论)：")

    # --- 测试功能 ---
    test_id = "5222012230568819"  # 测试帖子，需替换为要评论/点赞的真实的帖子ID
    test_comment = "111"          # 测试帖子，需替换为要评论内容

    if id:
        weibo.set_like(id, uid, gsid)
        print(f"查看结果：https://s.weibo.com/weibo?q={id}")
        if comment:
            weibo.comment(comment, id, uid, gsid)

    else:
        weibo.set_like(test_id, uid, gsid)
        print("查看结果：https://weibo.com/1/Q9eDB2nYv?refer_flag=1001030103_")
        if comment:
            weibo.comment(comment, test_id, uid, gsid)

    # weibo.set_like(test_id, uid, gsid) # 测试点赞功能
    # weibo.comment(test_comment, test_id, uid, gsid) # 测试评论功能