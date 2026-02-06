/**
 * Created by Administrator on 2015-07-26.
 */


var reg_id = /^[a-z0-9]{4,16}$/;																		// 아이디 검사식
var reg_pw = /^[a-zA-Z0-9\!\@\#\$\%\^\&\*]{4,16}/;													// 가입시 비밀번호 검사식
var login_pw = /^[a-zA-Z0-9\!\@\#\$\%\^\&\*]{4,16}/;													// 로그인시 비밀번호 검사식(웹하드 유입회원들 때문에 최소글자수 조정)
var reg_nick = /^[가-힝a-zA-Z0-9]{2,16}$/;															    // 닉네임 검사식
var reg_email = /^([\w\.-]+)@([a-z\d\.-]+)\.([a-z\.]{2,6})$/;										// 이메일 검사식
var reg_url = /^(https?:\/\/)?([a-z\d\.-]+)\.([a-z\.]{2,6})([\/\w\.-]*)*\/?$/;		                // URL 검사식
var reg_tel = /^[0-9]{3,4}$/;																			// 전화번호 검사식
var reg_coupon = /^[a-zA-Z0-9]{7,30}$/;																	// 쿠폰번호 검사식
var reg_ip = /^[0-9]{1,3}$/;

function test()
{
    alert("hi");
}

function ajaxSend(methodUrl, method, sendData, sFunction,dataType, ajaxType)
{
    $.ajax({
        url:methodUrl,
        cache:false,
        dataType:dataType,
        type:method,
        data:sendData,
        timeout:100000,
        error:function(request, status,error)
        {
            var fn = window[sFunction];
            if(typeof fn == "function")
            {
                fn(false,"");
            }
        },
        success:function(json)
        {
            var fn = window[sFunction];
            if(typeof fn == "function")
            {
                fn(true,json);
            }

        },
        beforeSend: function(){
            if(ajaxType != "") ajaxStart(ajaxType);
        },
        complete: function(){
            if(ajaxType != "") ajaxEnd(ajaxType);
        }
    });
}
function ajaxStart(ajaxType)
{
    switch(ajaxType)
    {
        case "intro":
            $('#ajax_indicator').css('position','absolute');
            $('#ajax_indicator').css('left', 0);
            $('#ajax_indicator').css('top', top.document.documentElement.scrollTop);
            $('#ajax_indicator').css('width', top.document.body.clientWidth);
            $('#ajax_indicator').css('height', top.document.body.clientHeight);
            $('#ajax_indicator').css({'filter' : 'alpha(opacity=70)', 'background-color' : '#ffffff', 'z-index' : '1000'});
            $('#ajax_indicator').show().fadeIn('fast');
            break;
        case "terms":
            $('#ajax_indicator').css('position','absolute');
            $('#ajax_indicator').css('left', 0);
            $('#ajax_indicator').css('top', 0);
            $('#ajax_indicator').css('width', top.document.body.clientWidth);
            $('#ajax_indicator').css('height', top.document.body.clientHeight);
            $('#ajax_indicator').css({'filter' : 'alpha(opacity=70)', 'background-color' : '#ffffff', 'z-index' : '1000'});
            $('#ajax_indicator').show().fadeIn('fast');
            break;


    }
}

function ajaxEnd(ajaxType)
{
    switch(ajaxType)
    {
        case "intro":
            $('#ajax_indicator').fadeOut();
            break;
        case "terms":
            $('#ajax_indicator').fadeOut();
            break;


    }
}

$.browserType = {
    mvSafari : false,
    mvUnsupportChrome : false,
    init : function()
    {
        var agent = navigator.userAgent.toLowerCase();
        var agent_info = agent.split(" ");
        for(var i=0; i<agent_info.length; i++)
        {
            if(agent_info[i].search("chrome") >= 0)
            {
                var sp1 = agent_info[i].split("/");
                if(sp1.length >= 2)
                {
                    var sp2 = sp1[1].split(".");
                    if(sp2.length >= 1)
                    {
                        if(parseInt(sp2[0]) < 50)
                        {
                            this.mvUnsupportChrome = true;
                        }
                        break;
                    }
                }
            }else if(agent_info[i].search("safari") >= 0)
            {
                this.mvSafari = true;
                break;
            }
        }
    },
    isJplayerSupport    : function(){ return this.mvSafari == false && this.mvUnsupportChrome == false;},
    isSafari            : function() {return this.mvSafari;},
    isUnsupportChorme   : function() {return this.mvUnsupportChrome;},

};

function common_getVersionOfIE () {

    var word;
    var version = "N/A";

    var agent = navigator.userAgent.toLowerCase();
    var name = navigator.appName;

    var opera = agent.search("opera|opr/");

    if ( opera == -1 ) {

        // IE old version ( IE 10 or Lower )
        if ( name == "Microsoft Internet Explorer" ) word = "msie ";

        else {
            // IE 11
            if ( agent.search("trident") > -1 ) word = "trident/.*rv:";

            // IE 12  ( Microsoft Edge )
            else if ( agent.search("edge/") > -1 ) word = "edge/";
        }
    }

    var reg = new RegExp( word + "([0-9]{1,})(\\.{0,}[0-9]{0,1})" );

    if (  reg.exec( agent ) != null  ) version = RegExp.$1 + RegExp.$2;

    return version;
}


///////////// need to include js-browser.js ////////////////
function common_GetBrowser()
{
    var vType ="";

    if(bowser.safari)          vType = "safari";
    else if(bowser.android)   vType = "android"; // 안드로이드 default browser
    else if(bowser.chrome)    vType = "chrome";
    else if(bowser.ios)       vType = "ios";     // iOS native browser
    else if(bowser.msie)      vType = "msie";
    else if(bowser.firefox)   vType = "firefox";
    else if(bowser.seamonkey) vType = "seamonkey";
    else if(bowser.blackberry)vType = "blackberry";
    else if(bowser.webos)     vType = "webos" ; // WEBOS native browser
    else if(bowser.silk)      vType = "silk";  // Amazon Kindle browser
    else if(bowser.bada)      vType = "bada";
    else if(bowser.tizen)     vType = "tizen";
    else if(bowser.sailfish)  vType = "sailfish";

    return vType;


    /*return $.browser.className;

     var vType ="";

     if($.browser.chrome)         vType = "chrome";
     else if($.browser.safari)   vType = "safari";
     else if($.browser.msie)     vType = "opera";
     else if($.browser.mozilla)  vType = "mozilla";

     return vType ;*/
}

function common_GetBrowser_Version()
{
    return bowser.version;
}
/////////////////////////////////////////////////////////
/////////// need to include js_browser-plugin-2.3.js
function common_GetBrowser_ClassName()
{
    return $.browser.className;
}
///////////////////////////////////////////////////

function include(script_filename) {
    document.write('<' + 'script');
    document.write(' language="javascript"');
    document.write(' type="text/javascript"');
    document.write(' src="' + script_filename + '">');
    document.write('</' + 'script' + '>');
}

// aync로 로그되어서 가끔 소스가 먼저로드되어 문제가 되는 경우가 있으므로 쓰지 말고 위의 include를 사용하자
function require(script) {
    $.ajax({
        url: script,
        dataType: "script",
        async: false,           // <-- This is the key
        success: function () {
            // all good...
        },
        error: function () {
            throw new Error("Could not load script " + script);
        }
    });
}
/////////////////////////////////////////////////////////////
/**
 * 별평점 출력하기
 **/
function starPoint(rate)
{
    var icon_100 = "<img src=\"../images/game/icon_100.gif\" style=\"margin:0px 1px;\" />";
    var icon_50 = "<img src=\"../images/game/icon_50.gif\" style=\"margin:0px 1px;\" />";
    var icon_0 = "<img src=\"../images/game/icon_0.gif\" style=\"margin:0px 1px;\" />";
    var result = "<span class=\"star_point\" style=\"margin:0; padding:0;\">";

    switch(rate)
    {
        case "10": result += icon_100 + icon_100 + icon_100 + icon_100 + icon_100; break;
        case "9" : result += icon_100 + icon_100 + icon_100 + icon_100 + icon_50; break;
        case "8" : result += icon_100 + icon_100 + icon_100 + icon_100 + icon_0; break;
        case "7" : result += icon_100 + icon_100 + icon_100 + icon_50  + icon_0; break;
        case "6" : result += icon_100 + icon_100 + icon_100 + icon_0   + icon_0; break;
        case "5" : result += icon_100 + icon_100 + icon_50  + icon_0   + icon_0; break;
        case "4" : result += icon_100 + icon_100 + icon_0   + icon_0   + icon_0; break;
        case "3" : result += icon_100 + icon_50  + icon_0   + icon_0   + icon_0; break;
        case "2" : result += icon_100 + icon_0   + icon_0   + icon_0   + icon_0; break;
        case "1" : result += icon_50  + icon_0   + icon_0   + icon_0   + icon_0; break;
        case "0" : result += icon_0   + icon_0   + icon_0   + icon_0   + icon_0; break;
        default  : result += icon_100 + icon_100 + icon_50  + icon_0   + icon_0; break;
    }

    result += "</span>";

    return result;
}

/**
 * 체크박스 전체 선택/해지
 * 전체선택/해지를 하고자 하는 체크박스의 name가 동일해야 한다.
 **/
var now_chk = false;
function checkAll(chkbox)
{
    if(now_chk) { now_chk = false; }
    else		{ now_chk = true; }

    $("input[name="+chkbox+"]").each(function() {
        $(this).prop("checked", now_chk);
    });
}

function inBoxNum()
{ //입력상자에 숫자만 입력받기
    if ((event.keyCode<48) || (event.keyCode>57)) event.returnValue=false;
}

function numberFormat(val)
{ //3자리마다 콤마 붙이기
    val = new String(val);
    if(val.length <= 3) return val;

    var loop = Math.ceil(val.length / 3);
    var offset = val.length % 3;

    if(offset==0) offset = 3;
    var ret = val.substring(0, offset);

    for(var i=1;i<loop;i++) {
        ret += "," + val.substring(offset, offset+3);
        offset += 3;
    }
    return ret;
}

function openWin(url, target, w, h, s)
{ //새창띄우기
    var winleft = (screen.width - w) / 2;
    var wintop = (screen.height - h) / 2 -20;
    if(s) s = 'yes';
    else s = 'no';
    var its = window.open(url,target,'width='+w+',height='+h+',top='+wintop+',left='+winleft+',scrollbars='+s);
    if(its) its.focus();
}

function inBoxNum()
{ //입력상자에 숫자만 입력받기
    if ((event.keyCode<48) || (event.keyCode>57)) event.returnValue=false;
}

function phoneCom(k)
{
    var strArr = new Array("SKT", "KT", "LGT");
    var retHtml = "";
    for(var i=0;i<strArr.length;i++)
    {
        retHtml += "<option value="+strArr[i];
        if(strArr[i] == k) retHtml += " selected ";
        retHtml += ">"+strArr[i]+"</option>";
    }
    document.write(retHtml);
    return false;
}

function phoneNum()
{
    var strArr = new Array("010", "011", "016", "017", "018", "019");
    var retHtml = "";
    for(var i=0;i<strArr.length;i++) retHtml += "<option value="+strArr[i]+">"+strArr[i]+"</option>";
    document.write(retHtml);
    return false;
}

function emailKind(k)
{
    var strArr = new Array("naver.com", "daum.net", "nate.com", "yahoo.co.kr", "hotmail.com", "dreamwiz.com", "empal.com", "hahafos.com", "gmail.com", "param.com", "korea.com", "freechal.com", "chollian.net", "hanmail.net");
    var retHtml = "";
    for(var i=0;i<strArr.length;i++)
    {
        retHtml += "<option value="+strArr[i];
        if(strArr[i] == k) retHtml += " selected ";
        retHtml += ">"+strArr[i]+"</option>";
    }
    document.write(retHtml);
    return false;
}

function YearKind(k)
{
    var retHtml = "";
    var thisDate = new Date();
    var thisYear = thisDate.getFullYear() - 200;
    var endYear = thisDate.getFullYear();
    for(var i=thisYear;i<=endYear;i++)
    {
        retHtml += "<option value="+i;
        if(i == k) retHtml += " selected ";
        retHtml += ">"+i+"</option>";
    }
    document.write(retHtml);
    return false;
}

function numTempKind(s, n, l, k)
{
    var retHtml = "";
    var num = 0;
    for(var i = s; i <= n;i++)
    {
        num = String(i);
        num = num.length < l ? "0"+num:num;
        retHtml += "<option value="+num;
        if(i == k) retHtml += " selected ";
        retHtml += ">"+num+"</option>";
    }
    document.write(retHtml);
    return false;
}

function ieCheck()
{
    var IE = /*@cc_on!@*/false;
    if(IE)
    {
        return true;
    }else
    {
        return false;
    }
}

(function($) {
    var cache = [];
    $.preLoadImages = function() {
        var args_len = arguments.length;
        for (var i = args_len; i--;) {
            var cacheImage = document.createElement('img');
            cacheImage.src = arguments[i];
            cache.push(cacheImage);
        }
    }
})(jQuery);



function chkMsgLength(intMax, objMsg, st)
{
    var length = lengthMsg(objMsg);
    //st.innerHTML = '('+length+'Byte / '+intMax+'Byte)';
    if (length > intMax)
    {
        alert(intMax+"Byte까지만 입력할 수 있습니다.");
        return false;
        //objMsg.value = assertMsg(intMax, objMsg.value, st);
    }else
    {
        return true;
    }
}

function lengthMsg(objMsg)
{
    var nbytes = 0;
    for (i = 0; i < objMsg.length; i++)
    {
        var ch = objMsg.charAt(i);
        if (escape(ch).length > 4)
        {
            nbytes += 2;
        }
        else if (ch == '\n')
        {
            if (objMsg.charAt(i - 1) != '\r')
            {
                nbytes += 1;
            }
        }
        else if (ch == '<' || ch == '>')
        {
            nbytes += 4;
        }
        else
        {
            nbytes += 1;
        }
    }
    return nbytes;
}




function FlashInsert(FlashIDName, FlashFileName, FlashWidth, FlashHeight, DNSSetting, WMODESetting, FlashBGColor, QSetting, FlashAlign)
{
    document.write('<OBJECT CLASSID="clsid:D27CDB6E-AE6D-11cf-96B8-444553540000"');
    document.write('CODEBASE="http://fpdownload.macromedia.com/get/flashplayer/current/swflash.cab#version=8,0,22,0" ');
    document.write(' ID="'+FlashIDName+'" WIDTH="' + FlashWidth + '" HEIGHT="' + FlashHeight + '" ALIGN="'+FlashAlign+'">');
    document.write('<PARAM NAME="movie" VALUE="'+ FlashFileName +'">');
    document.write('<PARAM NAME="quality" VALUE="'+QSetting+'">');
    document.write('<PARAM NAME="bgcolor" VALUE="'+FlashBGColor+'">');
    document.write('<PARAM NAME="wmode" VALUE="transparent">');
    document.write('<PARAM NAME="allowScriptAccess" VALUE="'+DNSSetting+'">');
    document.write('<EMBED SRC="'+ FlashFileName +'"  NAME="'+FlashIDName+'"');
    document.write(' WIDTH="' + FlashWidth + '" HEIGHT="' + FlashHeight + '" QUALITY="'+QSetting+'" BGCOLOR="'+FlashBGColor+'"');
    document.write(' ALLOWSCRIPTACCESS="'+DNSSetting+'" ALIGN="'+FlashAlign+'" WMODE="'+WMODESetting+'" TYPE="application/x-shockwave-flash" ');
    document.write(' PLUGINSPAGE="http://www.macromedia.com/go/getflashplayer" >');
    document.write('</EMBED>');
    document.write('</OBJECT>');
}



function common_popup_center_defend_parents(width, height) {
    var a = typeof window.screenX != 'undefined' ? window.screenX : window.screenLeft;
    var i = typeof window.screenY != 'undefined' ? window.screenY : window.screenTop;
    var g = typeof window.outerWidth!='undefined' ? window.outerWidth : document.documentElement.clientWidth;
    var f = typeof window.outerHeight != 'undefined' ? window.outerHeight: (document.documentElement.clientHeight - 22);
    var h = (a < 0) ? window.screen.width + a : a;
    var left = parseInt(h + ((g - width) / 2), 10);

    var top = parseInt(i + ((f-height) / 2.5), 10);
    return 'width=' + width + ',height=' + height + ',left=' + left + ',top=' + top + ',scrollbars=1';
}

function common_popup_center_select_monitor(width, height) {
    var a = typeof window.screenX != 'undefined' ? window.screenX : window.screenLeft;
    var g = typeof window.outerWidth!='undefined' ? window.outerWidth : document.documentElement.clientWidth;
    var h = (a < 0) ? window.screen.width + a : a;
    var left = parseInt(h + ((g - width) / 2), 10);

    var vAdd = 0;
    if(left >= screen.width) vAdd = screen.width;
    var x = screen.width/2 - 1400/2 + vAdd;
    var y = screen.height/2 - 800/2;
    return 'width=' + width + ',height=' + height + ',left=' + x + ',top=' + y + ',scrollbars=1';
}

function common_shuffle(o)
{
    for(var j, x, i = o.length; i; j = Math.floor(Math.random() * i), x = o[--i], o[i] = o[j], o[j] = x);
    return o;
};

function common_MakeCommaNumberFomat(v_Number)
{
    var tmps = v_Number.replace(/[^0-9]/g, '');
    var tmps2 = tmps.replace(/(\d)(?=(\d\d\d)+(?!\d))/g, "$1,");

    return tmps2;
}

function common_TimeDiff(v_StrDateTime1,v_StrDateTime2,v_Time)
{
    var vDatetime1 = new Date(v_StrDateTime1);
    var vDatetime2 = new Date(v_StrDateTime2);
    var vOne_day ;
    if(v_Time == "s") vOne_day= 1000;
    else if(v_Time == "m") vOne_day = 1000 * 60;
    else if(v_Time == "h") vOne_day = 1000 * 60 * 60;
    else if(v_Time == "d") vOne_day = 1000 * 60 * 60 * 24;

    var vDiffDate = (vDatetime2.getTime() - vDatetime1.getTime()) / vOne_day
    return vDiffDate;
}


var common_GetParameter = function (v_Param)
{
    /*var returnValue;
     var url = location.href;
     var parameters = (url.slice(0, url.length)).split('/');

     if(parameters.length > 0)
     return (parameters[parameters.length-1]);
     else
     return 0;*/

    v_Param = v_Param.replace(/[\[]/,"\\\[").replace(/[\]]/,"\\\]");
    var regexS = "[\\?&]"+v_Param+"=([^&#]*)";
    var regex = new RegExp( regexS );
    var results = regex.exec( window.location.href );
    if( results == null )
        return null;
    else
        return results[1];
}



function common_ShowDlg(v_FormName, vTargetURL, v_Action, v_Param, vWindowName, vWindowOption)
{
    var $form = $("#" + v_FormName);
    if( $form.length == 0)
        $form = $('<form></form>');

    $form.empty();

    $form.attr('action', vTargetURL);
    $form.attr('method',v_Action);
    $form.attr('name',v_FormName);
    $form.attr("id","v_FormName");
    $form.appendTo('body');

    var vJsonInfo = JSON.parse(v_Param);

    var vParamCount = vJsonInfo["param"].length;

    for(var i=0; i<vParamCount; i++)
    {
        var vParamInfo = vJsonInfo["param"][i];
        var vParamIndex= "param" + Number(i+1) ;
        var vParam    = $('<input type="hidden" value = "' + vParamInfo[vParamIndex][0]["value"] + '" name = "' +  vParamInfo[vParamIndex][0]["key"] + '">');
        $form.append(vParam );
    }

    var vNew_Window = window.open("",vWindowName,vWindowOption);
    $form.attr("target",vWindowName);
    $form.submit();
    vNew_Window.focus();
}



var Base64 = {

    // private property
    _keyStr : "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/=",

    // public method for encoding
    encode : function (input) {
        var output = "";
        var chr1, chr2, chr3, enc1, enc2, enc3, enc4;
        var i = 0;

        input = Base64._utf8_encode(input);

        while (i < input.length) {

            chr1 = input.charCodeAt(i++);
            chr2 = input.charCodeAt(i++);
            chr3 = input.charCodeAt(i++);

            enc1 = chr1 >> 2;
            enc2 = ((chr1 & 3) << 4) | (chr2 >> 4);
            enc3 = ((chr2 & 15) << 2) | (chr3 >> 6);
            enc4 = chr3 & 63;

            if (isNaN(chr2)) {
                enc3 = enc4 = 64;
            } else if (isNaN(chr3)) {
                enc4 = 64;
            }

            output = output +
                this._keyStr.charAt(enc1) + this._keyStr.charAt(enc2) +
                this._keyStr.charAt(enc3) + this._keyStr.charAt(enc4);

        }

        return output;
    },

    // public method for decoding
    decode : function (input) {
        var output = "";
        var chr1, chr2, chr3;
        var enc1, enc2, enc3, enc4;
        var i = 0;

        input = input.replace(/[^A-Za-z0-9\+\/\=]/g, "");

        while (i < input.length) {

            enc1 = this._keyStr.indexOf(input.charAt(i++));
            enc2 = this._keyStr.indexOf(input.charAt(i++));
            enc3 = this._keyStr.indexOf(input.charAt(i++));
            enc4 = this._keyStr.indexOf(input.charAt(i++));

            chr1 = (enc1 << 2) | (enc2 >> 4);
            chr2 = ((enc2 & 15) << 4) | (enc3 >> 2);
            chr3 = ((enc3 & 3) << 6) | enc4;

            output = output + String.fromCharCode(chr1);

            if (enc3 != 64) {
                output = output + String.fromCharCode(chr2);
            }
            if (enc4 != 64) {
                output = output + String.fromCharCode(chr3);
            }

        }

        output = Base64._utf8_decode(output);

        return output;

    },

    // private method for UTF-8 encoding
    _utf8_encode : function (string) {
        string = string.replace(/\r\n/g,"\n");
        var utftext = "";

        for (var n = 0; n < string.length; n++) {

            var c = string.charCodeAt(n);

            if (c < 128) {
                utftext += String.fromCharCode(c);
            }
            else if((c > 127) && (c < 2048)) {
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
    },

    // private method for UTF-8 decoding
    _utf8_decode : function (utftext) {
        var string = "";
        var i = 0;
        var c = c1 = c2 = 0;

        while ( i < utftext.length ) {

            c = utftext.charCodeAt(i);

            if (c < 128) {
                string += String.fromCharCode(c);
                i++;
            }
            else if((c > 191) && (c < 224)) {r
                c2 = utftext.charCodeAt(i+1);
                string += String.fromCharCode(((c & 31) << 6) | (c2 & 63));
                i += 2;
            }
            else {
                c2 = utftext.charCodeAt(i+1);
                c3 = utftext.charCodeAt(i+2);
                string += String.fromCharCode(((c & 15) << 12) | ((c2 & 63) << 6) | (c3 & 63));
                i += 3;
            }

        }

        return string;
    }

}

function StrToHex(str,hex){
    try{
        //hex = unescape(encodeURIComponent(str))
        //    .split('').map(function(v){
        //        return v.charCodeAt(0).toString(16)
        //    }).join('')

        var arr = [];
        for (var i = 0, l = str.length; i < l; i ++) {
            var hex = Number(str.charCodeAt(i)).toString(16);
            arr.push(hex);
        }
        return arr.join('');
    }
    catch(e){
        var errMsg = e.message;
        hex = str
        console.log('invalid text input: ' + str)
    }
    return hex
}

function HexToStr(hex,str){
    try{
        //str = decodeURIComponent(hex.replace(/(..)/g,'%$1'))
        var hexx = hexx.toString();//force conversion
        var str = '';
        for (var i = 0; i < hex.length; i += 2)
            str += String.fromCharCode(parseInt(hexx.substr(i, 2), 16));
        return str;
    }
    catch(e){
        var errMsg = e.message;
        str = hex
        console.log('invalid hex input: ' + hex)
    }
    return str
}

/////////////// user define property
String.prototype.replaceAt=function(index, character) {
    return this.substr(0, index) + character + this.substr(index+character.length);
}

String.prototype.hexEncode = function(){
    var hex, i;

    var result = "";
    for (i=0; i<this.length; i++) {
        hex = this.charCodeAt(i).toString(16);
        result += ("000"+hex).slice(-4);
    }

    return result
}

String.prototype.hexDecode = function(){
    var j;
    var hexes = this.match(/.{1,4}/g) || [];
    var back = "";
    for(j = 0; j<hexes.length; j++) {
        back += String.fromCharCode(parseInt(hexes[j], 16));
    }

    return back;
}

Date.prototype.yyyymmdd = function(v_addSerator) {
    var yyyy = this.getFullYear().toString();
    var mm = (this.getMonth()+1).toString(); // getMonth() is zero-based
    var dd  = this.getDate().toString();

    return yyyy + v_addSerator + (mm[1]?mm:"0"+mm[0]) + v_addSerator + (dd[1]?dd:"0"+dd[0]); // padding
};

if (!Array.prototype.indexOf)
{
    Array.prototype.indexOf = function(elt /*, from*/)
    {
        var len = this.length >>> 0;

        var from = Number(arguments[1]) || 0;
        from = (from < 0)
            ? Math.ceil(from)
            : Math.floor(from);
        if (from < 0)
            from += len;

        for (; from < len; from++)
        {
            if (from in this &&
                this[from] === elt)
                return from;
        }
        return -1;
    };
}
///////////////////////////////