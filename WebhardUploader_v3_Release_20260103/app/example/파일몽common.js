var login_check = "FAIL";
function common_login_check(l) {
    var call_url = "/member/login_check.php";
    var queryParameters = { 'get_info_level': l }
    $.ajax({
        type: 'post',
        async: false,
        url: call_url,
        data: queryParameters,
        dataType: 'html',
        success: function (res) {
            login_check = res;
        },
        error: function (request, status, error) {
            return "FAIL";
        }
    });
}

function common_login_check_callback(param, callback) {
    var call_url = "/api/member/get_member_info.php";
    $.ajax({
        type: 'post',
        async: false,
        url: call_url,
        data: param,
        dataType: 'json',
        success: function (res) {
            callback(res);
        },
        error: function (request, status, error) {
            alert(status);
        }
    });
}

function getTextLength(str) {
    var len = 0;
    for (var i = 0; i < str.length; i++) {
        if (escape(str.charAt(i)).length == 6) {
            len++;
        }
        len++;
    }
    return len;
}

function param_regexp(param_value, type) {
    if (type == "email") {
        var re = new RegExp(/^[0-9a-zA-Z]([-_\.]?[0-9a-zA-Z])*@[0-9a-zA-Z]([-_\.]?[0-9a-zA-Z])*\.[a-zA-Z]{2,3}$/i);
        if (!re.test(param_value)) {
            return false;
        }

        return true;
    }

    if (type == "id") {
        var re = regExp = (/^[a-z0-9]{4,12}$/);
        if (!re.test(param_value)) {
            return false;
        }

        return true;
    }

    if (type == "pw") {
        var re = regExp = (/^[a-zA-Z0-9_.!@#$%^&*()]{4,40}$/);
        if (!re.test(param_value)) {
            return false;
        }

        return true;
    }

    if (type == "join_pw") {
        var length_check = (/^[a-zA-Z0-9_.!@#$%^&*()]{10,16}$/);
        var string_check = (/^(?=.*[a-zA-Z])(?=.*[0-9]).{10,16}$/g);
        var overlap_check = (/(\w)\1\1\1\1\1/);

        if (!length_check.test(param_value)) {
            return "length_error";
        }

        if (!string_check.test(param_value)) {
            return "string_error";
        }

        if (overlap_check.test(param_value)) {
            return "overlap_error";
        }

        return true;
    }
}

function param_replace(str) {
    var RegExpJS = "<script[^>]*>(.*?)</script>";
    str = str.replace(RegExpJS, "");

    var RegExpCSS = "<style[^>]*>(.*?)";
    str = str.replace(RegExpCSS, "");

    var RegExpHG = "(/[ㄱ-ㅎ|ㅏ-ㅣ|가-힣]/)";
    str = str.replace(RegExpHG, "");

    return str;
}

function login_form_check() {
    var user_id = $("#user_id").val();
    var user_pw = $("#user_pw").val();

    user_id = param_replace(user_id);
    user_pw = param_replace(user_pw);
    /*
      if(!param_regexp(user_id, "email")){
        alert("이메일이 올바르지 않습니다.");
        return;
      }
    */
    if (!param_regexp(user_id, "id") && !param_regexp(user_id, "email")) {
        alert("ID가 올바르지 않습니다.");
        return;
    }
    if (!param_regexp(user_pw, "pw")) {
        alert("비밀번호가 올바르지 않습니다.");
        return;
    }

    var login_keep = "N";
    if ($("input:checkbox[name='login_keep']").is(":checked")) {
        login_keep = "Y";
    }

    login_proc(user_id, user_pw, login_keep);
}

function checkKoreanAlert(el, message = "한글은 사용할 수 없습니다.") {
  var koreanPattern = /[ㄱ-ㅎㅏ-ㅣ가-힣]/;

  if (koreanPattern.test(el.value)) {
    alert(message);
    el.value = "";
  }

  //return false;
}


function launcher_login_form_check() {
    var user_id = $("#user_id").val();
    var user_pw = $("#user_pw").val();

    user_id = param_replace(user_id);
    user_pw = param_replace(user_pw);
    /*
      if(!param_regexp(user_id, "email")){
        alert("이메일이 올바르지 않습니다.");
        return;
      }
    */
    if (!param_regexp(user_id, "id") && !param_regexp(user_id, "email")) {
        alert("ID가 올바르지 않습니다.");
        return;
    }
    if (!param_regexp(user_pw, "pw")) {
        alert("비밀번호가 올바르지 않습니다.");
        return;
    }

    var login_keep = "N";
    if ($("input:checkbox[name='login_keep']").is(":checked")) {
        login_keep = "Y";
    }

    launcher_login_proc(user_id, user_pw, login_keep);
}


//복귀자 이벤트
function set_common_comeback_event(event_type) {

    var queryParameters = { "event_type": event_type };

    var call_url = "/event/comeback_event_ajax.php";

    $.ajax({
        type: "post",
        async: false,
        url: call_url,
        data: queryParameters,
        dataType: "json",
        success: function (res) {

            if (res.comeback_bonus_point > 0) {
                //alert("복귀 이벤트 " + res.comeback_bonus_point + "bp 지급되었습니다.");
                alert(res.comeback_bonus_point.toString().replace(/\B(?=(\d{3})+(?!\d))/g, ",") + "BP 가 지급 되었습니다.");
            }

        },
        error: function (request, status, error) {
            alert(status);
        }
    });
}

function login_proc(user_id, user_pw, login_keep) {
    var call_url = "/member/login_proc.php";
    var queryParameters = { 'user_id': user_id, 'user_pw': user_pw, 'login_keep': login_keep }
    $.ajax({
        type: 'post',
        async: false,
        url: call_url,
        data: queryParameters,
        dataType: 'html',
        success: function (res) {
            if (res != "SUCCESS") {
                if (res != "FAIL") {
                    alert(res);
                } else {
                    alert("아이디 또는 비밀번호를 다시 확인해 주세요.");
                }
                return;
            }
            if (login_keep != "join") {//로그인
                set_common_comeback_event("login");
                login_success_proc();
            }
            else {//회원가입
                //alert('지금 파일몽 충전하시면,\r\n최대 50%할인과 30만 포인트의 혜택을 드려요!');
                //document.location.href = '/charge/point.html';
                //document.location.href = "/";
				login_success_proc();
            }
        },
        error: function (request, status, error) {
           // alert(status);
        }
    });
}

function launcher_login_proc(user_id, user_pw, login_keep) {
    var call_url = "/member/login_proc.php";
    var queryParameters = { 'user_id': user_id, 'user_pw': user_pw, 'login_keep': login_keep }
    $.ajax({
        type: 'post',
        async: false,
        url: call_url,
        data: queryParameters,
        dataType: 'html',
        success: function (res) {
            if (res != "SUCCESS") {
                if (res != "FAIL") {
                    alert(res);
                } else {
                    alert("아이디 또는 비밀번호를 다시 확인해 주세요.");
                }
                return;
            }
            if (login_keep != "join") {//로그인
                launcher_login_success_proc();
            }
            else {//회원가입
                //alert('지금 파일몽 충전하시면,\r\n최대 50%할인과 30만 포인트의 혜택을 드려요!');
                //document.location.href = '/charge/point.html';
                document.location.href = "/launcher/list.html";
            }
        },
        error: function (request, status, error) {
            alert(status);
        }
    });
}


function login_success_proc() {
    //location.reload();
    common_login_check_callback({ 'get_info_type': 'S_all' }, login_success_proc_callback);
}

function launcher_login_success_proc() {
    //location.reload();
    common_login_check_callback({ 'get_info_type': 'S_all' }, launcher_login_success_proc_callback);
}


function login_success_proc_callback(res) {

    //로그인했으니 회원가입 관련쿠키 삭제
    $.removeCookie('alter_j', { path: '/' });

    if (res.result !== "SUCCESS") {
        location.reload();
        return;
    }

    var login_cnt = getCookie('login_cnt');
    var move_url_ = getCookie('move_url');
    deleteCookie('move_url'); // 쿠키 삭제

    var isFirstPayEvent = (res.data.auth !== "Y" && !res.data.pay_last_date && login_cnt < 2);
    var isChargeEvent   = (res.data.auto_pay_idx === "" && res.data.cash_base <= 2000 && login_cnt < 2);

    // 가입축하 이벤트
    if (res.data.ad_type === "B") {
        alert("가입축하 1,000bp 가 적립되었습니다");
        location.href = "/event/etoland_event.html";
        return;
    }

    // 파트너 유입 처리
    if (move_url_ && move_url_ !== "undefined" && move_url_ !== "") {
        if (move_url_.indexOf("filemong.com") !== -1) {
            location.href = move_url_;
        } else if (isFirstPayEvent) {
            alert("첫결제 이벤트 진행중!\n\n지금 첫결제 회원만 구매할 수 있는\n\n초특가 패키지를 확인해 보세요.");
            location.href = "/charge/point.html";
        } else {
            location.href = "/";
        }
        return;
    }

    // 기본 처리 (파트너 유입 X)
    if (isFirstPayEvent) {
        alert("첫결제 이벤트 진행중!\n\n지금 첫결제 회원만 구매할 수 있는\n\n초특가 패키지를 확인해 보세요.");
        location.href = "/charge/point.html";
    } else if (isChargeEvent) {
        alert("파일몽 포인트 충전 이벤트 진행 중!\n\n초특가 패키지, 50% 할인, 30만 보너스 지급 등\n\n지금 바로 모든 혜택을 확인해보세요~");
        location.href = "/charge/point.html";
    } else {
        location.reload();
    }
}


function launcher_login_success_proc_callback(res) {
    if (res.result == "SUCCESS") {

        //var login_cnt = getCookie('login_cnt');

        location.reload();

    } else {
        location.reload();
    }
}


//function getCookie(name) {
//    var nameOfCookie = name + "=";
//    var x = 0;
//    while (x <= document.cookie.length) {
//        var y = (x + nameOfCookie.length);
//        if (document.cookie.substring(x, y) == nameOfCookie) {
//            if ((endOfCookie = document.cookie.indexOf(";", y)) == -1)
//                endOfCookie = document.cookie.length;
//            return unescape(document.cookie.substring(y, endOfCookie));
//        }
//        x = document.cookie.indexOf(" ", x) + 1;
//        if (x == 0)
//            break;
//    }
//    return "";
//}

function getCookie(name) {
    const cookies = document.cookie.split(';');
    for (let cookie of cookies) {
        cookie = cookie.trim();
        if (cookie.startsWith(name + '=')) {
            return decodeURIComponent(cookie.substring(name.length + 1));
        }
    }

    return ""; // null 대신 빈 문자열 반환
}


function deleteCookie(name, path = '/', domain) {
  let cookie = `${name}=; expires=Thu, 01 Jan 1970 00:00:00 UTC; path=${path};`;
  if (domain) {
    cookie += ` domain=${domain};`;
  }
  document.cookie = cookie;
}




//이벤트용
//function login_success_proc_callback(res){
//  if(res.result=="SUCCESS"){
//    if(res.data.auth!="Y" && !res.data.pay_last_date){
//      //location.href="/event/sin_event_page.html";
//      location.reload();
//    }else{
//      location.reload();
//    }
//  }else if(res.result=="SUCCESS2"){
//	  alert("파일몽 추석선물 대잔치 이벤트 진행 중!\n지금 추석선물 초특가 패키지와 함께\n50% 할인 + 30만 보너스 추가지급까지\n이벤트 기간 동안 특별한 혜택을 만나보세요~");
//	  document.location.href="/charge/point.html";
//
//  }else{
//    location.reload();
//  }
//}

function login_out(user_id) {
    var call_url = "/member/logout_proc.php";
    var queryParameters = { 'user_id': user_id }
    $.ajax({
        type: 'post',
        async: false,
        url: call_url,
        data: queryParameters,
        dataType: 'html',
        success: function (res) {
            //location.reload();
            location.href = "/";
        },
        error: function (request, status, error) {
            alert(status);
        }
    });
}

//launcher 전용 로그아웃!
function launcher_login_out(user_id) {
    var call_url = "/member/logout_proc.php";
    var queryParameters = { 'user_id': user_id }
    $.ajax({
        type: 'post',
        async: false,
        url: call_url,
        data: queryParameters,
        dataType: 'html',
        success: function (res) {
            //location.reload();
            location.href = "/launcher/list.html";
        },
        error: function (request, status, error) {
            alert(status);
        }
    });
}


function common_check_all(name_all, name_chk) {
    if ($("input:checkbox[name='" + name_all + "']").is(":checked")) {
        $("input:checkbox[name='" + name_chk + "']").prop('checked', true);
    } else {
        $("input:checkbox[name='" + name_chk + "']").prop('checked', false);
    }
}

function common_check_val(name_chk) {
    var check_list = "";
    $("input[name=" + name_chk + "]:checkbox").each(function () {
        if ($(this).is(":checked")) {
            if (check_list) {
                check_list = check_list + "|";
            }
            check_list = check_list + $(this).val();
        }
    });
    return check_list;
}

function common_contents_view(bbs_idx, seller_id) {
    // view_page_open(bbs_idx, seller_id, 'N');
    contents_layer_open(bbs_idx, '', 0, '');
}

function common_alter_login(url) {
    // 파트너 처리 -->>
    let alter_j = $.cookie('alter_j');
    if (alter_j && alter_j != 'undefined') {
        //alert('회원가입후 이용해주세요.');
        $.removeCookie('alter_j', { path: '/' });
        $('#modalJoin').modal();
        return;
    }
    // <<-- 파트너 처리
    alert('로그인후 이용해주세요.');
    if (url) {
        location.href = url;
    }
}

// 성인인증 필요 시 호출
function common_alter_auth_adult(url) {
    var $layer = $('#common_adultPop');
    if ($layer.length === 0) return;

    // URL 저장 (없으면 기본값 사용)
    $layer.data('href', url || '/member/auth_adult.html');

    // 모달 띄우기
    $layer.modal('show');
}

// 성인인증 확인 버튼 -> 저장해둔 URL로 이동
$(document).on('click', '#adult_ok_btn', function () {
    var $layer = $('#common_adultPop');
    
    $layer.modal('hide');

    var to = $('#common_adultPop').data('href') || '/member/auth_adult.html';
    location.href = to;
});

function popup_upload() {
    window.open('/contents/popup_upload.html', 'upload', 'width=800,height=970,toolbar=no,menubar=no,scrollbars=yes,resizable=yes');
}

function popup_upload_req(idx) {
    window.open('/contents/popup_upload.html?req_idx=' + idx, 'upload', 'width=800,height=970,toolbar=no,menubar=no,scrollbars=yes,resizable=yes');
}

function popup_upload_test() {
    window.open('/contents/popup_upload.test.html', 'upload', 'width=800,height=970,toolbar=no,menubar=no,scrollbars=yes,resizable=yes');
}

function control_iframe_open(url, options) {
    var pop_opt = options;
    $("#control_layer").html("<iframe id='control_iframe' src='" + url + "'></iframe>");
}

function common_get_size(size) {

    if (size < 1024) {
        return size + "B";
    } else if (size < Math.pow(1024, 2)) {
        var s2 = size / Math.pow(1024, 1);
        return s2.toFixed(0) + "K";
    } else if (size < Math.pow(1024, 3)) {
        var s2 = size / Math.pow(1024, 2);
        return s2.toFixed(0) + "M";
    } else if (size < Math.pow(1024, 4)) {
        var s2 = size / Math.pow(1024, 3);
        return s2.toFixed(1) + "G";
    } else {
        var s2 = size / Math.pow(1024, 4);
        return s2.toFixed(1) + "T";
    }
}

function copyright_js(file_name, page) {

    $("body").css('overflow', 'hidden');
    $("#copyright_layer").css('display', 'block');

    var call_url = "/agreement/" + file_name;
    var queryParameters = { 'page': page }
    $.ajax({
        type: 'post',
        async: false,
        url: call_url,
        data: queryParameters,
        dataType: 'html',
        success: function (res) {
            $("#copyright_layer").html(res);
        },
        error: function (request, status, error) {
            alert(status);
        }
    });
}

function copyright_search_js(file_name, page, keyword) {

    $("body").css('overflow', 'hidden');
    $("#copyright_layer").css('display', 'block');

    var call_url = "/agreement/" + file_name;
    var queryParameters = { 'page': page, 'keyword': keyword }
    $.ajax({
        type: 'post',
        async: false,
        url: call_url,
        data: queryParameters,
        dataType: 'html',
        success: function (res) {
            $("#copyright_layer").html(res);
        },
        error: function (request, status, error) {
            alert(status);
        }
    });
}

function copyright_close() {
    $("body").css('overflow', '');
    $("#copyright_layer").css('display', 'none');
}

function copyright_showCoords(event) {
    var targ;
    if (!e) {
        var e = window.event;
    }
    if (e.target) {
        targ = e.target;
    } else if (e.srcElement) {
        targ = e.srcElement;
    }

    var tname;
    tname = targ.className;
    if (tname == "view-body") {
        copyright_close();
    }
}
/*
function layer_move(id_name, url, params){
  var call_url = url;
  var queryParameters = params;
  $.ajax({
    type : 'post',
    async: false,
    url  : call_url,
    data : queryParameters,
    dataType : 'html',
    success: function( res ){
      $("#"+id_name).html(res);
    },
    error:function(request,status,error){
      alert( status );
    }
  });
}
*/
function search_layer_view() {
    setTimeout(function () {
        $('#modalFind').modal();
    }, 400);
}
function naver_login(url, msg) {
    if (msg) {
        $.cookie("msg", msg, { path: '/' });
    }
    if (url) {
        if (url != "/") {
            location.href = url;
        } else {
            common_login_check_callback({ 'get_info_type': 'S_all' }, login_success_proc_callback);
        }
    } else {
        //location.reload();
        common_login_check_callback({ 'get_info_type': 'S_all' }, login_success_proc_callback);
    }
}

function bookmarksite(title, url) {
    // Internet Explorer
    if (document.all) {
        window.external.AddFavorite(url, title);
    }
    // Google Chrome
    else if (window.chrome) {
        alert("Ctrl+D키를 누르시면 즐겨찾기에 추가하실 수 있습니다.");
    }
    // Firefox
    else if (window.sidebar) {
        window.sidebar.addPanel(title, url, "");
    }
    // Opera
    else if (window.opera && window.print) {
        var elem = document.createElement('a');
        elem.setAttribute('href', url);
        elem.setAttribute('title', title);
        elem.setAttribute('rel', 'sidebar');
        elem.click();
    }
    else if (window.external) {
        window.external.AddFavorite(url, title);
    }
}

function ajax_html_print(call_url, query_param, print_area_id) {

    $.ajax({
        type: 'post',
        async: false,
        url: call_url,
        data: query_param,
        dataType: 'html',
        success: function (res) {
            $('#' + print_area_id).html(res);
        },
        error: function (request, status, error) {
            alert(status);
        }
    });
}

function ajax_json_callback(call_url, param, callback) {
    var queryParameters = param;
    $.ajax({
        type: 'post',
        async: false,
        url: call_url,
        data: queryParameters,
        dataType: 'json',
        success: function (res) {
            callback(res);
        },
        error: function (request, status, error) {
            alert(status);
        }
    });
}

function ajax_json_callback_test(call_url, param, callback) {
    var queryParameters = param;
    $.ajax({
        type: 'post',
        async: false,
        url: call_url,
        data: queryParameters,
        dataType: 'text',
        success: function (res) {
            console.log(res);
        },
        error: function (request, status, error) {
            alert(status);
        }
    });
}

function ajax_html_callback(call_url, param, callback) {
    var queryParameters = param;
    $.ajax({
        type: 'post',
        async: false,
        url: call_url,
        data: queryParameters,
        dataType: 'html',
        success: function (res) {
            callback(res);
        },
        error: function (request, status, error) {
            alert(status);
        }
    });
}

function ajax_html_callback_test(call_url, param, callback) {
    var queryParameters = param;
    $.ajax({
        type: 'post',
        async: false,
        url: call_url,
        data: queryParameters,
        dataType: 'text',
        success: function (res) {
            console.log(res);
        },
        error: function (request, status, error) {
            alert(status);
        }
    });
}

function restrain_alert(idx, action) {
    let call_url = "/member/restrain_alert.php";
    let query_param = { 'idx': idx, 'action': action }
    $.ajax({
        type: 'post',
        async: false,
        url: call_url,
        data: query_param,
        dataType: 'text',
        success: function (res) {
            alert(res);
        },
        error: function (request, status, error) {
            alert(status);
        }
    });
}

function number_format(x) {
    return x.toString().replace(/\B(?=(\d{3})+(?!\d))/g, ",");
}


//연동동의
//중개동의 check 2024-05-10 사용 안함 처리!
/*
function mediate_check(){
	
    var call_url = "/seller/mediate_check_ajax.php";
    $.ajax({
        type : "post",
        async : false,
        url : call_url,
        dataType : "json",
        success: function(res){
            if(res.result == "false"){
                mediate_js();
            }
        },
        error: function(request, status, error){
            alert(status);
        }
    });
}
*/

//연동동의 prc
function mediate_share_prc() {

    var call_url = "/seller/mediate_share_prc.php";

    $.ajax({
        type: "post",
        async: false,
        url: call_url,
        dataType: "json",
        success: function (res) {

            if (res.result == "SUCCESS") {
                alert("컨텐츠 연동동의 완료.");
                mediate_close();
            } else {
                alert("컨텐츠 연동동의 실패.\n 관리자 에게 문의 바랍니다.");
            }

        },
        error: function (request, status, error) {
            alert(status);
        }
    });
}


//중개동의 pop 열기
function mediate_js() {

    $("body").css('overflow', 'hidden');
    $("#mediate_layer").css('display', 'block');

    var call_url = "/design/template/mediate_agree_layer.html";

    $.ajax({
        type: 'post',
        async: false,
        url: call_url,
        dataType: 'html',
        success: function (res) {
            $("#mediate_layer").html(res);
        },
        error: function (request, status, error) {
            alert(status);
        }
    });
}

//중개 동의 pop 닫기
function mediate_close() {
    $("body").css('overflow', '');
    $("#mediate_layer").css('display', 'none');
}

//클릭카운트 log
function common_click_count_log(wid_num,idx_num,url_str) {
    //wid_num 8추천관 9배너 만 허용
    if (wid_num == "8" || wid_num == "9") {

        // URL에서 idx 값을 추출
        if(wid_num == "8"){//추천관

            //url 에 문자열 포함
            if(url_str.indexOf("planitem_view") == -1){//  존재하지 않음
                location.href = url_str;
                return false;
            }

            var idx = url_str.split("group_idx=")[1];

        }else if(wid_num == "9"){
            var idx = idx_num;
        }

        if(Number(idx) > 0) {
			var call_url = "/contents/common_click_count_ajax.php";
			var queryParameters = { 'wid_num': wid_num, 'parents_idx': idx }
			$.ajax({
				type: 'post',
				async: false,
				url: call_url,
				data: queryParameters,
				dataType: 'html',
				success: function (res) {
					//alert(res);
				},
				error: function (request, status, error) {
					//alert( status );
				}
			});	
        }
		
        location.href = url_str;
        return false;

    }
}

//결제이벤트 당첨여부 확인
function cash_event_check(user_id) {

    var call_url = "/event/cash_event_check_ajax.php";

    $.ajax({
        type: "post",
        async: false,
        url: call_url,
        dataType: "json",
        success: function (res) {
            if (res.result == "true") {//팝업?
                alert(user_id + " 님 \n이벤트에 당첨되셨습니다.\n경품 수령에 필요한 정보 입력페이지로 이동합니다.\n해당 당첨자 정보 입력 창은 2월21일 17시 까지 입력 바랍니다.");
                document.location.href = "/event/cash_event.html";
            }
        },
        error: function (request, status, error) {
            alert(status);
        }
    });
}


//결제후 회원 point 변경 pc view에서만 사용!
function common_mem_point_change() {

    //var call_url = "/event/cash_event_check_ajax.php";
    var call_url = "/member/common_mem_point_change_ajax.php";

    $.ajax({
        type: "post",
        async: false,
        url: call_url,
        dataType: "json",
        success: function (res) {
            if (res.result == "true") {
                let have_point = res.have_point;
                let have_point_b = res.have_point_b;
                let have_point_c = res.have_point_c;
                let have_point_f = res.have_point_f;

                document.getElementById("have_point").innerHTML = have_point+"<span> P</span>";
                document.getElementById("have_point_b").innerHTML = have_point_b+"<span> B</span>";
                document.getElementById("have_point_c").innerHTML = have_point_c+"<span> 장</span>";
                document.getElementById("have_point_f").innerHTML = have_point_f+"<span> 일</span>";
            }
        },
        error: function (request, status, error) {
            alert(status);
        }
    });
}

//페이지 유지및 쿠키 생성
function common_set_cookie(name,value,time,domain){

    var call_url = "/contents/set_cookie_ajax.php";

    var param = {
        'name': name,
        'value': value,
        'time': time,
        'domain': domain
    };

    $.ajax({
        url: call_url,
        type: 'post',
        dataType: 'json',
        data: param
        ,
        success: function(res) {
            if (res.success) {
                //alert(res.msg);
            } else {
                //alert("실패: " + res.msg);
            }
        },
        error: function(xhr, status, error) {
            //alert("에러: " + status);
        }
    });
}

document.cookie = "crossCookie=bar; SameSite=None; Secure";