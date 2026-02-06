//declare const InstallTrigger: any;
var baseKeyStr = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/=";
var Base64Ex = /** @class */ (function () {
    function Base64Ex() {
    }
    Base64Ex.encode = function (input) {
        var output = "";
        var chr1, chr2, chr3, enc1, enc2, enc3, enc4;
        var x = 0;
        input = Base64Ex._utf8_encode(input);
        while (x < input.length) {
            chr1 = input.charCodeAt(x++);
            chr2 = input.charCodeAt(x++);
            chr3 = input.charCodeAt(x++);
            enc1 = chr1 >> 2;
            enc2 = ((chr1 & 3) << 4) | (chr2 >> 4);
            enc3 = ((chr2 & 15) << 2) | (chr3 >> 6);
            enc4 = chr3 & 63;
            if (isNaN(chr2))
                enc3 = enc4 = 64;
            else if (isNaN(chr3))
                enc4 = 64;
            output = output + baseKeyStr.charAt(enc1) + baseKeyStr.charAt(enc2) + baseKeyStr.charAt(enc3) + baseKeyStr.charAt(enc4);
        }
        return output;
    };
    Base64Ex._utf8_encode = function (input) {
        input = input.replace(/\r\n/g, "\n");
        var utftext = "";
        for (var n = 0; n < input.length; n++) {
            var c = input.charCodeAt(n);
            if (c < 128)
                utftext += String.fromCharCode(c);
            else if ((c > 127) && (c < 2048)) {
                utftext += String.fromCharCode((c >> 6) | 192);
                utftext += String.fromCharCode((c & 63) | 128);
            }
            else {
                utftext += String.fromCharCode((c >> 12) | 224);
                utftext += String.fromCharCode(((c >> 6) & 63) | 128);
                utftext += String.fromCharCode((c & 63) | 128);
            }
        }
        return utftext;
    };
    Base64Ex.decode = function (input) {
        var output = "";
        var chr1, chr2, chr3;
        var enc1, enc2, enc3, enc4;
        var x = 0;
        input = input.replace(/[^A-Za-z0-9\+\/\=]/g, "");
        while (x < input.length) {
            enc1 = baseKeyStr.indexOf(input.charAt(x++));
            enc2 = baseKeyStr.indexOf(input.charAt(x++));
            enc3 = baseKeyStr.indexOf(input.charAt(x++));
            enc4 = baseKeyStr.indexOf(input.charAt(x++));
            chr1 = (enc1 << 2) | (enc2 >> 4);
            chr2 = ((enc2 & 15) << 4) | (enc3 >> 2);
            chr3 = ((enc3 & 3) << 6) | enc4;
            output = output + String.fromCharCode(chr1);
            if (enc3 != 64)
                output = output + String.fromCharCode(chr2);
            if (enc4 != 64)
                output = output + String.fromCharCode(chr3);
        }
        output = Base64Ex._utf8_decode(output);
        return output;
    };
    Base64Ex._utf8_decode = function (utftext) {
        var string = "";
        var x = 0;
        var c;
        var c1;
        var c2;
        var c3;
        c = c1 = c2 = 0;
        while (x < utftext.length) {
            c = utftext.charCodeAt(x);
            if (c < 128) {
                string += String.fromCharCode(c);
                x++;
            }
            else if ((c > 191) && (c < 224)) {
                c2 = utftext.charCodeAt(x + 1);
                string += String.fromCharCode(((c & 31) << 6) | (c2 & 63));
                x += 2;
            }
            else {
                c2 = utftext.charCodeAt(x + 1);
                c3 = utftext.charCodeAt(x + 2);
                string += String.fromCharCode(((c & 15) << 12) | ((c2 & 63) << 6) | (c3 & 63));
                x += 3;
            }
        }
        return string;
    };
    return Base64Ex;
}());
var Launcher = /** @class */ (function () {
    function Launcher() {
        this.FVer = "2107260";
        this.FSchema = 'filejolauncher';
        this.FStartPort = [45110, 55110];
        this.FProto = '';
        this.FPort = -1;
        this.FXHRType = -1;
        // 클래스 프로퍼티를 사전 선언하여야 한다
        this.FBrowser = { isChrome: false, isFirefox: false, isSafari: false, isIE: false, isEtc: false };
        this.getBrowser();
    }
    Launcher.prototype.showLog = function (msg) {
        // console.log(msg);
    };
    Launcher.prototype.showError = function (msg) {
        // console.error(msg);
    };
    Launcher.prototype.getBrowser = function () {
        var agent = navigator.userAgent.toLowerCase();
        if (agent.indexOf("chrome") != -1) {
            this.FBrowser.isChrome = true;
        }
        else if (agent.indexOf("safari") != -1) {
            this.FBrowser.isSafari = true;
        }
        //else if(agent.indexOf("Opera")!=-1){ this.browser.isOpera=true; }
        else if (agent.indexOf("firefox") != -1) {
            this.FBrowser.isFirefox = true;
        }
        else if (agent.indexOf("msie") != -1 || agent.indexOf('trident') != -1) {
            this.FBrowser.isIE = true;
        }
        else
            this.FBrowser.isEtc = true;
        this.showLog(this.FBrowser);
        return;
    };
    Launcher.prototype.searchLauncher = function (cb_failed, rdata, cb_succ) {
        var _this = this;
        setTimeout(function () {
            _this.searchPort();
        }, 0);
        if (this.FPort <= 0) {
            setTimeout(function () {
                _this.searchPort();
            }, 500);
        }
        setTimeout(function () {
            if (_this.FPort <= 0) {
                // if (window.confirm(messageText.installMsg)) {
                //     // //window.location.href = jsonObj.install;
                //     // if (x !== undefined){
                //     //     x(errCode.notInstall);
                //     // }
                // }
                if (cb_failed != null)
                    cb_failed(rdata);
            }
            else {
                if (cb_succ != null)
                    cb_succ(rdata);
            }
        }, 900);
    };
    Launcher.prototype.createXHR = function () {
        var xhr = null;
        if (window.XMLHttpRequest) {
            xhr = new XMLHttpRequest();
        }
        else {
            //IE 5 and 6 will use the ActiveX control
            xhr = new ActiveXObject("Microsoft.XMLHTTP");
        }
        if ("withCredentials" in xhr) {
            this.FXHRType = 1;
            return xhr;
        }
        else {
            this.FXHRType = 2;
            return null;
        }
        /*
            var xhr = new XMLHttpRequest();
            if ("withCredentials" in xhr) {
              // XHR for Chrome/Firefox/Opera/Safari.
              this.FXHRType = 1;
              return xhr;
            } else if (window.XDomainRequest) { //ie8, 9
              try {
                this.FXHRType = 2;
                return new window.XDomainRequest();
              } catch (e) {
                try {
                  this.FXHRType = 3;
                  return new ActiveXObject("Msxml2.XMLHTTP");
                } catch (e1) {
                  try {
                    this.FXHRType = 4;
                    return new ActiveXObject("Microsoft.XMLHTTP");
                  } catch (e2) {
                    this.FXHRType = 0;
                    return null;
                  }
                }
              }
            } else {
              // CORS not supported.
              this.FXHRType = 0;
              return null;
            }
          */
    };
    Launcher.prototype.searchPort = function () {
        for (var i = this.FStartPort[0]; i < this.FStartPort[0] + 3; i++) {
            try {
                this.initConnection('http://127.0.0.1:', i);
            }
            catch (e) {
                this.showLog(e);
            }
        }
        for (var j = this.FStartPort[1]; j < this.FStartPort[1] + 3; j++) {
            try {
                this.initConnection('https://localhost:', j);
            }
            catch (e) {
                this.showLog(e);
            }
        }
        return;
    };
    Launcher.prototype.initConnection = function (AProto, APort) {
        var _this = this;
        var client = this.createXHR();
        if (client == null)
            return;
        if (this.FPort > 0)
            return;
        var url = AProto + APort.toString() + "/init";
        // client.timeout = 1500; // << ie7: error
        try {
            client.open("post", url);
        }
        catch (e) {
            return;
        }
        client.onreadystatechange = function () {
            if (client.readyState == 4 && client.status == 200) {
                _this.FProto = AProto;
                _this.FPort = APort;
            }
        };
        client.onload = function () {
            if (client.responseXML) {
                _this.FProto = AProto;
                _this.FPort = APort;
            }
            else if (client.responseText) {
                _this.FProto = AProto;
                _this.FPort = APort;
            }
        };
        setTimeout(function () {
            client.send(Base64Ex.encode(_this.FSchema)); //todo base64
        }, 0);
    };
    Launcher.prototype.download = function (values, cb_succ, rdata) {
        if (this.FPort <= 0)
            return;
        var url = this.FProto + this.FPort.toString() + "/down";
        var client = this.createXHR(); //new XMLHttpRequest();
        try {
            client.open("post", url);
        }
        catch (e) {
            return;
        }
        //xmlHttp.timeout = 1500; << ie7: error
        if (this.FXHRType == 1) {
            client.onreadystatechange = function () {
                if (client.readyState == 4 && client.status == 200) {
                    if (cb_succ != null)
                        cb_succ(rdata);
                }
            };
        }
        else {
            client.onload = function () {
                if (client.responseText) {
                    if (cb_succ != null)
                        cb_succ(rdata);
                }
                else if (client.responseXML) {
                    if (cb_succ != null)
                        cb_succ(rdata);
                }
            };
        }
        setTimeout(function () {
            client.send(values);
        }, 0);
    };
    Launcher.prototype.upload = function (values, cb_succ, rdata) {
        if (this.FPort <= 0)
            return;
        var url = this.FProto + this.FPort.toString() + "/upload";
        var client = this.createXHR(); //new XMLHttpRequest();
        try {
            client.open("post", url);
        }
        catch (e) {
            return;
        }
        //xmlHttp.timeout = 1500; << ie7: error
        if (this.FXHRType == 1) {
            client.onreadystatechange = function () {
                if (client.readyState == 4 && client.status == 200) {
                    if (cb_succ != null)
                        cb_succ(rdata);
                }
            };
        }
        else {
            client.onload = function () {
                if (client.responseText) {
                    if (cb_succ != null)
                        cb_succ(rdata);
                }
                else if (client.responseXML) {
                    if (cb_succ != null)
                        cb_succ(rdata);
                }
            };
        }
        setTimeout(function () {
            client.send(values);
        }, 0);
    };
    Launcher.prototype.open_dir = function (types, cb_succ) {
        var _this = this;
        if (this.FPort <= 0)
            return;
        var url = this.FProto + this.FPort.toString() + "/opendir";
        //alert(url);
        var client = this.createXHR();
        try {
            client.open("post", url);
        }
        catch (e) {
            return;
        }
        //xmlHttp.timeout = 1500; << ie7: error
        client.onreadystatechange = function () {
            if (client.readyState == 4 && client.status == 200) {
                cb_succ(client.responseText);
                _this.showLog(client.responseText);
                //json
                //alert(xmlHttp.responseText.substr(0,10));
            }
        };
        client.onerror = function () {
            _this.showLog('onerror - xhr.readyState: ' + client.readyState);
            _this.showLog('xhr.status: ' + client.status);
        };
        client.onload = function () {
            if (client.responseText) {
                //alert(url + '  ' + xmlHttp.responseText + ' port=' + openPort);
            }
            else if (client.responseXML) {
                //alert(url + '  ' + xmlHttp.responseText + ' port xml=' + openPort);
            }
        };
        setTimeout(function () {
            client.send(Base64Ex.encode(types));
        }, 0);
    };
    return Launcher;
}());
var launcher = new Launcher();
function launch_download(values, cb_succ, cb_failed, rdata) {
    if (launcher.FPort <= 0) {
        //console.log('launch_download first');
        launcher.searchLauncher(cb_failed, rdata);
        setTimeout(function () {
            launcher.download(values, cb_succ, rdata);
        }, 1000);
    }
    else {
        //console.log('launch_download not first');
        launcher.download(values, cb_succ, rdata);
    }
}
function launch_upload(values, cb_succ, cb_failed, rdata) {
    if (launcher.FPort <= 0) {
        //console.log('launch_download first');
        launcher.searchLauncher(cb_failed, rdata);
        setTimeout(function () {
            launcher.upload(values, cb_succ, rdata);
        }, 1000);
    }
    else {
        //console.log('launch_download not first');
        launcher.upload(values, cb_succ, rdata);
    }
}
function launch_dir(types, cb_succ, cb_failed, rdata, cb_json) {
    if (launcher.FPort <= 0) {
        //console.log('launch_dir first');
        launcher.searchLauncher(cb_failed, rdata, cb_succ);
        setTimeout(function () {
            launcher.open_dir(types, cb_json);
        }, 1000);
    }
    else {
        //console.log('launch_dir not first');
        launcher.open_dir(types, cb_json);
    }
}
function launch_check(cb_succ, cb_failed) {
    launcher.searchLauncher(cb_failed, null, cb_succ);
}
