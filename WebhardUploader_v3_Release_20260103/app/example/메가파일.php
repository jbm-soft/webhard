<html>
<head>
    <meta http-equiv="Content-Type" content="text/html; charset=euc-kr">
    <meta http-equiv="X-UA-Compatible" content="IE=edge,chrome=1"/>
    <title>★ 메가파일 ★ 디지털 컨텐츠의 중심</title>
    <link href="/css/style.css" rel="stylesheet" type="text/css"/>
</head>
<script type="text/javascript" src="../editor/js/HuskyEZCreator.js" charset="euc-kr"></script>
<script type="text/javascript" src='/js/common.js'></script>
<script type="text/javascript" src='/js/Ajax.js'></script>
<script type="text/javascript" src='/js/SelectControl.js'></script>
<script type="text/javascript" src='/HamtEditor/HamtEditor.js'></script>
<script type="text/javascript" src='/HamtEditor/flashWriter.js'></script>
<script type="text/javascript" src='/easy_editor/easyEditor.js'></script>
<script type="text/javascript" src="/js/libs/jquery/1.8/jquery.min.js"></script>
<script type="text/javascript" src="/js/common_client.js?v_1.0"></script>
<script type="text/javascript" src="/js/websock_client.js?v_1.0"></script>
<script>
    var _loginid = 'dkfvkrh09';

    if(window.screen.height > 924)
    {
        window.resizeTo(860, 925);
    }
    else if(window.screen.height < 800)
    {
        window.resizeTo(860, 760);
    }

    var ajax = new ajax('ajax');
    var sc = new SelectControl();

    var minpoint = [];
    var perpoint = [];

    
    perpoint[1] = '10';
    minpoint[1] = '50';
    
    perpoint[2] = '10';
    minpoint[2] = '50';
    
    perpoint[3] = '10';
    minpoint[3] = '50';
    
    perpoint[4] = '10';
    minpoint[4] = '50';
    
    perpoint[5] = '10';
    minpoint[5] = '50';
    
    perpoint[6] = '10';
    minpoint[6] = '50';
    
    perpoint[9] = '10';
    minpoint[9] = '50';
    
    perpoint[12] = '10';
    minpoint[12] = '30';
    
    perpoint[14] = '10';
    minpoint[14] = '50';
    
    perpoint[15] = '20';
    minpoint[15] = '50';
    
    perpoint[1] = '10';
    minpoint[1] = '50';
    
    perpoint[2] = '10';
    minpoint[2] = '50';
    
    perpoint[3] = '10';
    minpoint[3] = '50';
    
    perpoint[4] = '10';
    minpoint[4] = '50';
    
    perpoint[5] = '10';
    minpoint[5] = '50';
    
    perpoint[6] = '10';
    minpoint[6] = '50';
    
    perpoint[8] = '10';
    minpoint[8] = '50';
    
    perpoint[9] = '10';
    minpoint[9] = '50';
    
    perpoint[12] = '10';
    minpoint[12] = '30';
    
    perpoint[14] = '10';
    minpoint[14] = '50';
    
    perpoint[15] = '20';
    minpoint[15] = '50';
    

    function get_humansize(size)
    {
        var size_array = [' Byte', ' KB', ' MB', ' GB', ' TB'];

        for (var i = 0; size > 1024; i++)
        {
            size /= 1024;
        }

        if (i == 0)
            return size + ' ' + size_array[i];
        else
        {
            return (parseInt(parseFloat(size) * 100) / 100) + size_array[i];
        }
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

    function set_totalsize()
    {
        var category = document.getElementById('category').value;
        if(!category)
            return;
        var cashobj = document.getElementById('cash');
        var tsizeobj = document.getElementById('tsize');

        var launcherlist = g_UploadList;
        var count = launcherlist.length;
        var info;
        var totalsize = 0;

        for(var i = 0; i < count; i++)
        {
            info = launcherlist[i].size;
            totalsize += parseInt(info);
        }

        var result = Math.ceil(totalsize / (1024*1024*100)) * perpoint[category];

        if(result < minpoint[category])
            result = minpoint[category];

        var f = document.input_form;

        if(f.subcategory.value == "59" )
        {
            result = "0";
        }

        cashobj.innerHTML = result;
        tsizeobj.innerHTML = get_humansize(totalsize);
    }

    function change_category(val)
    {
        if(val == 1 || val == 2 || val == 3 || val == 5 || val == 9 || val == 10) {
            document.getElementById('subcategory_2').style.display = '';
        } else {
            document.getElementById('subcategory_2').style.display = 'none';
        }

        ajax.loadXMLDoc('ajax_subcategoryset.php?category='+val);
        subCategoryCheck(val);
    }

    function change_category_sub(val)
    {
        var category = input_form.category.value;

        ajax.loadXMLDoc('ajax_subcategoryset_2.php?category='+category+'&subcategory='+val);
    }

    function isValidImg(str)
    {
        var re = new RegExp("(&lt;|<)+[\/]{0,1}(img)[^\f\n\r\t\v]*","gi");
        var matcharray = str.match(re);
        return (!matcharray);
    }

    function getFileExtension(filePath){
        var lastIndex = -1;
        lastIndex  = filePath.lastIndexOf('.');
        var extension = "";

        if(lastIndex != -1){
            extension = filePath.substring( lastIndex+1, filePath.len );
        }else{
            extension = "";
        }
        return extension;
    }

    function cut_str(obj) {
        alert("제목은 100바이트 이하로 적어 주세요.");

        var text = $(obj).val();
        var leng = text.length;
        while(getTextLength(text) > 100){
            leng--;
            text = text.substring(0, leng);
        }
        $(obj).val(text);
    }

    function check_form()
    {
        /*var n_chk = ;

        if(n_chk == 1){
            $('.download_pro').removeClass('on');
            $('.dim').css('display', 'block');
            return false;
        }*/

        var f = document.input_form;
        oEditors.getById["content"].exec("UPDATE_IR_FIELD", []);

        if(!f.title.value)
        {
            alert('제목을 입력하세요');
            f.title.focus();
            return false;
        }

        var pattern =  /[^(0-9a-zA-Zㄱ-ㅎㅏ-ㅣ가-힝\!\[\]\(\)\+\-\.\,\=\n\s)]/gi;

        if (pattern.test(f.title.value)) {
            alert('특수문자는 ! [ ] ( ) + = - . , 만 사용가능합니다.\n입력한 문자는 사용이 불가능합니다.');
            f.title.focus();
            return false;
        }

        if (f.keyword.value.length > 30)
        {
            alert('검색단어는 30자까지 가능합니다.');
            f.keyword.focus();
            return false;
        }

        if(!f.category.value)
        {
            alert('카테고리를 선택하세요');
            f.category.focus();
            return false;
        }

        if(!f.subcategory.value)
        {
            alert('서브 카테고리를 선택하세요');
            f.subcategory.focus();
            return false;
        }

        

        if(f.subcategory.value == 117 && !f.cashprice.value)
        {
            alert('캐시를 입력하세요');
            f.cashprice.focus();
            return false;
        }

        var megaboxlink = '';
        var content2 = ed != null ? ed.getHtml() : '';

        if(megaboxlink && !content2)
        {
            alert('박스홍보 내용을 입력하세요');
            if (ed != null) {
                ed.focus();
            }
            return false;
        }
        f.content2.value = content2;

        if(!f.content.value)
        {
            alert('내용을 입력하세요');
            set_iframe_focus();
            return false;
        }

        if(isValidImg(f.content.value))
        {
            if(f.category.value==1 || f.category.value==2 || f.category.value==3 || f.category.value==5 || f.category.value==15)
            {
                alert('스샷을 올려주세요');
                set_iframe_focus();
                return false;
            }
        }

        //console.log(g_UploadList);

        var launcherlist = g_UploadList;
        var count = launcherlist.length;
        var info;
        var totalsize = 0;
        var fileExtension;

        for(var i = 0; i < count; i++)
        {
            info = launcherlist[i].size;
            totalsize += parseInt(info);

            fileExtension = getFileExtension(g_UploadList[i].file.toLowerCase());

            if ( _loginid != 'musicc01' && _loginid != 'musicc02' ) {
                if( fileExtension=='mp3') { alert('음원파일은 업로드가 불가능 합니다.'); return false; }
                if(f.category.value==8) {
                    if(fileExtension=='alz' || fileExtension=='zip') {
                        alert('음원파일은 업로드가 불가능 합니다.');
                        return false;
                    }
                }
            }

            if( (f.category.value==1 || f.category.value==2 || f.category.value==3 || f.category.value==5 || f.category.value==11) && f.megabox.checked == false)
                //if( (f.category.value==2 || f.category.value==3 || f.category.value==8) && f.megabox.checked == false)
            {
                switch(fileExtension)
                {
                    case 'alz':
                    case 'ace':
                    case 'arc':
                    case 'arj':
                    case 'b64':
                    case 'bh':
                    case 'bhx':
                    case 'bz':
                    case 'bz2':
                    case 'ear':
                    case 'cab':
                    case 'egg':
                    case 'enc':
                    case 'gz':
                    case 'ha':
                    case 'hqx':
                    case 'ice':
                    case 'jar':
                    case 'lha':
                    case 'lzh':
                    case 'mim':
                    case 'lcd':
                    case 'iso':
                    case 'nrg':
                    case 'pak':
                    case 'rar':
                    case 'tar':
                    case 'tbz':
                    case 'tbz2':
                    case 'tgz':
                    case 'uue':
                    case 'uu':
                    case 'war':
                    case 'xxe':
                    case 'z':
                    case 'zip':
                    case 'zoo':
                    case '7z':
                    case 'exe':
                        // 음악카테고리 압축파일 업로드 불가
                        alert('압축파일 및 실행파일은 업로드가 불가능 합니다.');
                        return false;
                        break;
                }
            }
            else
            {
                switch(fileExtension)
                {
                    case 'exe':
                    case 'bat':
                    case 'com':
                    case 'scr':
                    case 'lnk':
                        alert(fileExtension+' 파일은 업로드가 불가능 합니다.');
                        return false;
                        break;
                }
            }
        }

        if (totalsize <= 0)
        {
            alert('전송할 파일이 없습니다');
            return false;
        }

        var mode;
        var megaboxtype = '1';

        mode = f.mode.value;

        if (f.megabox.checked)
        {
            mode = 'megabox';

            if (f.megaboxtype[0].checked)
                megaboxtype = '1';
            else
                megaboxtype = '2';
        }

        f.totalsize.value = totalsize;
        f.mode.value = mode;
        f.megaboxtype.value = megaboxtype;
        f.megaboxlink.value = megaboxlink;

        ViewWaitButton();

        $.ajax({
            url: "ajax_save_new.php",
            type: "POST",
            data: {
                "totalsize": totalsize,
                "category": f.category.value,
                "subcategory": f.subcategory.value,
                "title": f.title.value,
                "content": f.content.value,
                "keyword": f.keyword.value,
                "itembold": f.itembold.value,
                "itemcolor": f.itemcolor.value,
                "itemprice": f.itemprice.value,
                "color": f.color.value,
                "bid": f.bid.value,
                "price": f.cashprice.value,
                "mode": mode,
                "megaboxtype": megaboxtype,
                "copyrightno": f.copyrightno.value,
                "megabox_link": megaboxlink,
                "content2": f.content2.value,
                "megabox_image": f.megabox_image.value,
                "serverip": f.serverip.value,
                "menu": f.menu.value,
                "submenu": f.submenu.value,
                "newcategory": f.category.value,
                "newsubcategory": f.subcategory2.value,
                "file_list": launcherlist,
            },
            dataType: "script",
            async: false,
            cache: false,
            success: function(data) {
                //console.log(data);
            }
        });
    }

    function ViewWaitButton()
    {
        document.getElementById('btnSave').style.display = 'none';
        document.getElementById('btnProgress').style.display = '';
    }

    function ViewSaveButton()
    {
        document.getElementById('btnSave').style.display = '';
        document.getElementById('btnProgress').style.display = 'none';
    }

    function Upload(param1, param2)
    {
        $("#param").val(param1);
        $("#param_jp").val(param2);

        send_data('start_up',{'servicecode':'1','e_data':$("#param").val()},{'servicecode':'1','e_data':$("#param_jp").val()});

        self.close();
    }

    function noSpecialChar( o ) {
        var sChar = String.fromCharCode( event.keyCode );

        if( sChar.match( /[^(0-9a-zA-Zㄱ-ㅎㅏ-ㅣ가-힝\!\[\]\(\)\+\-\.\,\=\n\s)]/gi ) ){
            alert('특수문자는 ! [ ] ( ) + = - . , 만 사용가능합니다.\n입력한 문자는 사용이 불가능합니다.');
            event.keyCode = 0;
            event.preventDefault() ;
        }
    }

    function delSpecialChar( o ) {
        var sChar = o.value;

        if( sChar.match( /[^(0-9a-zA-Zㄱ-ㅎㅏ-ㅣ가-힝\!\[\]\(\)\+\-\.\,\=\n\s)]/gi ) ){
            alert("특수문자는 ! [ ] ( ) + = - . , 만 사용가능합니다.\n제목에 입력한 특수문자는 삭제 되었습니다.");
            o.value = sChar.replace(/[^(0-9a-zA-Zㄱ-ㅎㅏ-ㅣ가-힝\!\[\]\(\)\+\-\.\,\=\n\s)]/gi, "");
        }
    }

    function cashpriceCheck() {
        var f = document.input_form;
        var str = f.cashprice;

        if(str.value.match(/[^0-9]/)){
            alert("숫자만 입력이 가능합니다.");
            str.value = '';
            str.focus();
            return false;
        }

        var price = parseInt(str.value);

        if(price < 10 || price > 10000){
            alert("10캐시~10000캐시까지 10캐시 단위로 입력해주세요.");
            str.value = '';
            str.focus();
            return false;
        }
        if(price%10 > 0){
            alert("10캐시~10000캐시까지 10캐시 단위로 입력해주세요.");
            str.value = '';
            str.focus();
            return false;
        }

        if(price > 9)
        {
            if (f.itempricecheck)
                f.itempricecheck.checked = true;
            checkset('price', true);
        }
    }

    function subCategoryCheck(str) {
        var f = document.input_form;

        if(str == 117) {	// 희귀 카테고리
            document.getElementById('cash').style.display = 'none';
            f.cashprice.style.display = '';
            f.cashprice.focus();
        } else {
            document.getElementById('cash').style.display = '';
            f.cashprice.style.display = 'none';
            f.cashprice.value = '';

            if(f.subcategory.value == "59" )
            {
                document.getElementById('cash').innerHTML = "0";
            }
        }
    }

    function set_color2(obj, color)
    {
        var f = document.input_form;
        var colors = document.getElementById('colorlist').getElementsByTagName('img');

        if(!obj)
            obj = colors[0];

        for(var i = 0 ; i < colors.length ; i++)
        {
            if(colors[i] == obj)
            {
                colors[i].style.borderWidth='1px';
                colors[i].style.borderColor = '#009999';
            }
            else
                colors[i].style.borderWidth='0px';
        }
        f.color.value = color;
        document.getElementById('itemcolorcheck').checked = true;
        checkset('color', true);

        apply2();
    }

    function unset_color2()
    {
        var f = document.input_form;
        var colors = document.getElementById('colorlist').getElementsByTagName('img');

        for(var i = 0 ; i < colors.length ; i++)
        {
            colors[i].style.borderWidth='0px';
        }
        f.color.value = '';

        apply2();
    }

    function checkset(item, check)
    {
        if(check)
            check = 1;
        else
            check = 2;

        var f = document.input_form;

        eval('f.item'+item+'.value = "'+check+'";');
        apply2();
    }

    function apply2()
    {
        var f = document.input_form;
        f.title.style.color = f.color.value;

        if (f.itembold.value == 1)
            f.title.style.fontWeight = 'bold';
        else
            f.title.style.fontWeight = 'normal';
    }

    function checkAgent()
    {
        var f = document.input_form;

        if(!Trim(f.search.value))
        {
            alert('저작권검색 제목을 입력하세요.');
            f.search.value = '';
            f.search.focus();
            return false;
        }

        ajax.loadXMLDoc('ajax_copyrightcontent.php?agent=&search='+f.search.value);
    }

    function checkEnter(btn)
    {
        if(btn==13)
            checkAgent();
    }





    var g_UploadList = [];
    const _PORT = 54700;

    $(document).ready(function () {
        $("#btnSelect").click(function() {
            request_connect(_PORT);
        });

        $("#btnDelItem").click(function () {
            var vLeftUploadList = [];
            var vCountDel = 0;

            var i=0;

            $("#upload_file_list li").each(function(){
                if($(this).find(":checkbox:eq(0)").is(":checked" ) == true )
                {
                    g_UploadList.splice(i, 1);
                    vCountDel++;
                }else
                {
                    vLeftUploadList.push($(this).text());
                    i++;
                }
            })

            if(vCountDel > 0)
            {
                represhUploadList(vLeftUploadList);
            }else{
                alert('삭제 파일을 선택해주세요.');
                return;
            }

            set_totalsize();
        })
    });

    function request_connect(v_Port){
        connect('127.0.0.1',v_Port,'websock_connect_result');

        set_action('up_start_result'    , 'websock_up_start_result');
        set_action("upload_list_result" , 'websock_upload_list_result');
    }

    function represhUploadList(v_UploadList)
    {
        var html = "";
        $("#upload_file_list").empty();

        $.each(v_UploadList, function(index,value){
            html += "<li><input type='checkbox'> " + value + "</li>";
        })

        $("#upload_file_list").append(html)
    }

    function websock_connect_result(v_bResult, v_Port, v_Stop)
    {
        if(!v_bResult)
        {
            if(v_Stop)
            {
                alert("Connect Failed");
                return;
            }

            connect('127.0.0.1',v_Port,'websock_connect_result');
        }
        else
        {
            //alert('conn_success');
            send_data('upload_list', {'servicecode':'1'});
        }
    }

    function websock_up_start_result(v_Data)
    {
        var vRecvData = JSON.parse(v_Data);

        if(vRecvData.result != "ok")
        {
            alert("start failed");
        }
    }

    function websock_upload_list_result(v_Data)
    {
        var vRecvData = JSON.parse(v_Data);
        var vDecodeData = fromHex(vRecvData.result);
        var vJsonData = JSON.parse(vDecodeData);

        var html = "";
        var f_arr = [];
        var f_len = 0;
        var file_name = "";

        for(var i=0; i<vJsonData.list.length; i++)
        {
            /*if(vJsonData.list[i].folder != "")
            {
                html +=  "<li> <input type='checkbox' >"  + vJsonData.list[i].folder + "</li>";
            }*/

            for(var j=0; j<vJsonData.list[i].files.length; j++)
            {
                f_arr = vJsonData.list[i].files[j].file.split("/");
                f_len = f_arr.length;
                file_name = f_arr[f_len-1];

                html += "<li><input type='checkbox'> " + file_name + "</li>";
                g_UploadList.push(vJsonData.list[i].files[j]);
            }
        }

        set_totalsize();

        $("#upload_file_list").append(html);
    }

    function fromHex(h) {
        var s = '';
        for (var i = 0; i < h.length; i+=2) {
            s += String.fromCharCode(parseInt(h.substr(i, 2), 16));
        }
        return decodeURIComponent(escape(s));
    }
</script>
<!-- HamtEditor 설정 -->

<link href="/HamtEditor/HamtEditor.css" type="text/css" rel="stylesheet"/>
<script type="text/javascript">
    function ViewPopupItem()
    {
        var f = document.input_form;
        var color = f.color.value;

        if(color)
            color = color.split('#')[1];
        var bold = f.itembold.value;

        window.open('popup_item.php?color='+color+'&bold='+bold, 'itemapply', 'width=500 height=180');
    }

    function megaboxFormYN(str)
    {
        if(str == 'Y')
        {
            document.getElementById('megaboxForm').style.display = '';
            document.getElementById('megabox_msg').style.display = '';
            document.getElementById('content2').vlaue = '';
        }
        else
        {
            document.getElementById('megaboxForm').style.display = 'none';
            document.getElementById('megabox_msg').style.display = 'none';
        }
    }

    function megaboxOpenYN()
    {
        var form = document.input_form;

        if(form.megabox.checked == true)
            document.getElementById('megaboxOpen').style.display = '';
        else
            document.getElementById('megaboxOpen').style.display = 'none';
    }
</script>

<body id="writebody" topmargin="5px" leftmargin="5px" bottommargin="5px" rightmargin="5px">

<form name="input_form" action="ajax_save_new.php" method="post">
    <input type='hidden' name='color' value=''>
    <input type='hidden' name='itemcolor' value='2'>
    <input type='hidden' name='itembold' value='2'>
    <input type='hidden' name='itemprice' value='2'>
    <input type='hidden' name='bid' value=''>
    <input type='hidden' name='mode' value=''>
    <input type='hidden' name='megabox_image'>
    <input type='hidden' name='menu' value="">
    <input type='hidden' name='submenu' value="">
    <input type='hidden' name='totalsize' value="">
    <input type='hidden' name='mode' value="">
    <input type='hidden' name='megaboxtype' value="">
    <input type='hidden' name='megaboxlink' value="">
    
    <input type='hidden' name='copyrightno' value='x'>
    
    <input type='hidden' name='param' id="param">
    <input type='hidden' name='param_jp' id="param_jp">
    <input type='hidden' name='time' id="time">

    <table id="writeform" width="100%" border="0" align="center" cellpadding="10" cellspacing="0">
        <tr>
            <td width="100%" align='center'>
                <table border="0" cellpadding="0" cellspacing="0" bgcolor="#E9EAED" width="810">
                    <tr>
                        <td background="//img.megafile.co.kr/images/webhard/view/webhard_table_01.gif" width="5" height="5"></td>
                        <td background="//img.megafile.co.kr/images/webhard/view/webhard_table_02.gif" height="5"></td>
                        <td background="//img.megafile.co.kr/images/webhard/view/webhard_table_03.gif" width="5" height="5"></td>
                    </tr>
                    <tr>
                        <td background="//img.megafile.co.kr/images/webhard/view/webhard_table_08.gif" width="5"></td>
                        <td align="center">
                            <!--  -->
                            <table border="0" cellpadding="0" cellspacing="0" width="799" background="//img.megafile.co.kr/images/webhard/view/webhard_bar_02.gif">
                                <tr>
                                    <td background="//img.megafile.co.kr/images/webhard/view/webhard_bar_01.gif" width="10" height="45"></td>
                                    <td width="155" background="//img.megafile.co.kr/images/webhard/view/webhard_bar_03_02.gif"></td>
                                    <td width="514"></td>
                                    <td width="120" background="//img.megafile.co.kr/images/webhard/view/webhard_bar_04.gif"></td>
                                    <td width="10" background="//img.megafile.co.kr/images/webhard/view/webhard_bar_05.gif" height="45"></td>
                                </tr>
                            </table>
                            <!--  -->
                            <table border="0" cellpadding="0" cellspacing="0" width="799">
                                <tr>
                                    <td height="13"></td>
                                </tr>
                            </table>
                            <!--  -->
                            <table cellspacing="0" width="791" height="31" bgcolor="#FFFFFF" style="border-collapse:collapse;">
                                <tr>
                                    <td bgcolor="#FAFAFB" width="96" height="30" style="padding-left:14px; border-top-width:1; border-right-width:0; border-bottom-width:1; border-left-width:1; border-top-color:rgb(214,215,220); border-right-color:rgb(230,231,235); border-bottom-color:rgb(214,215,220); border-left-color:rgb(214,215,220); border-top-style:solid; border-right-style:none; border-bottom-style:solid; border-left-style:solid;">
                                        <img src="//img.megafile.co.kr/images/webhard/view/webhard_icon_01.gif" align="absmiddle">&nbsp;&nbsp;제 목
                                    </td>
                                    <td style="padding-left:7px; padding-right:3px; border-top-width:1; border-right-width:1; border-bottom-width:1; border-left-width:0; border-top-color:rgb(214,215,220); border-right-color:rgb(214,215,220); border-bottom-color:rgb(214,215,220); border-left-color:rgb(230,231,235); border-top-style:solid; border-right-style:solid; border-bottom-style:solid; border-left-style:none;">
                                        <table width="100%" border=0>
                                            <tr>
                                                <td>
                                                    <input type="text" name="title" id="title" style="width:100%" onblur='delSpecialChar(this)' onKeyPress='noSpecialChar(this)' onKeyup="if(getTextLength(this.value) > 100){ cut_str(this);}" />
                                                </td>
                                                <td width="212" align="center">
                                                    <img src="//img.megafile.co.kr/images/webhard/write/webhard_write_bt_01.gif" onclick="window.open('/cleancenter/copylist_popup.php','copylist_popup','top=50,left=50,width=690,height=580,scrollbars=yes')" style='cursor:hand' align="absmiddle">
                                                    <img src="//img.megafile.co.kr/images/webhard/write/webhard_write_bt_08.gif" onclick="window.open('/cleancenter/jehuelist_popup.php','jehuelist_popup','top=100,left=100,width=690,height=580,scrollbars=yes')" style='cursor:hand' align="absmiddle">
                                                </td>
                                            </tr>
                                        </table>
                                    </td>
                                </tr>
                                <tr>
                                    <td bgcolor="#FAFAFB" width="96" height="30" style="padding-left:14px; border-top-width:0; border-right-width:0; border-bottom-width:1; border-left-width:1; border-top-color:rgb(214,215,220); border-right-color:rgb(230,231,235); border-bottom-color:rgb(214,215,220); border-left-color:rgb(214,215,220); border-top-style:solid; border-right-style:none; border-bottom-style:solid; border-left-style:solid;">
                                        <img src="//img.megafile.co.kr/images/webhard/view/webhard_icon_01.gif" align="absmiddle">&nbsp;&nbsp;검색단어
                                    </td>
                                    <td style="padding-left:10px; padding-right:10px; border-top-width:0; border-right-width:1; border-bottom-width:1; border-left-width:0; border-top-color:rgb(214,215,220); border-right-color:rgb(214,215,220); border-bottom-color:rgb(214,215,220); border-left-color:rgb(230,231,235); border-top-style:solid; border-right-style:solid; border-bottom-style:solid; border-left-style:none;">
                                        <input type="text" name="keyword" id="textfield3" style="width:100%">
                                    </td>
                                </tr>
                                
                                <tr>
                                    <td bgcolor="#FAFAFB" width="96" height="30" style="padding-left:14px; border-top-width:0; border-right-width:0; border-bottom-width:1; border-left-width:1; border-top-color:rgb(214,215,220); border-right-color:rgb(230,231,235); border-bottom-color:rgb(214,215,220); border-left-color:rgb(214,215,220); border-top-style:solid; border-right-style:none; border-bottom-style:solid; border-left-style:solid;">
                                        <img src="//img.megafile.co.kr/images/webhard/view/webhard_icon_01.gif" align="absmiddle">&nbsp;&nbsp;아이템적용
                                    </td>
                                    <td style="padding:2px; border-top-width:0; border-right-width:1; border-bottom-width:1; border-left-width:0; border-top-color:rgb(214,215,220); border-right-color:rgb(214,215,220); border-bottom-color:rgb(214,215,220); border-left-color:rgb(230,231,235); border-top-style:solid; border-right-style:solid; border-bottom-style:solid; border-left-style:none;">
                                        <table width="100%" border="0" align="center" cellpadding="0" cellspacing="0">
                                            <tr>
                                                <td style="padding:10px">
                                                    <table width="100%" border="0" cellpadding="5" cellspacing="0">
                                                        <tr align="center">
                                                            <td background="//img.megafile.co.kr/images/table/bar_bg01_02.gif" width="95"><font color="white">아이템명</font></td>
                                                            <td background="//img.megafile.co.kr/images/table/bar_bg01_02.gif" width="90"><font color="white">보유수량</font></td>
                                                            <td background="//img.megafile.co.kr/images/table/bar_bg01_02.gif"><font color="white">컬러선택</font></td>
                                                            <td background="//img.megafile.co.kr/images/table/bar_bg01_02.gif" width="85"><font color="white">선택</font></td>
                                                        </tr>
                                                        <tr style="border:1px solid #DDDDDD;">
                                                            <td align="center" bgcolor="#FFFFFF" style="border-width:0px 1px 1px 1px; border-color:#DDDDDD; border-style:solid;">제목컬러</td>
                                                            <td align="center" bgcolor="#FFFFFF" style="border-width:0px 1px 1px 0px; border-color:#DDDDDD; border-style:solid;">0</td>
                                                            <td align="center" bgcolor="#FFFFFF" style="border-width:0px 1px 1px 0px; border-color:#DDDDDD; border-style:solid;">
                                                                <table width="100" border="0" cellspacing="0" cellpadding="0" id=colorlist>
                                                                    <tr>
                                                                        <td><img src="//img.megafile.co.kr/images/color1.gif" style='border:1px solid white;' width="17" height="17" color='#940C61' onclick="set_color2(this, '#940C61')"></td>
                                                                        <td><img src="//img.megafile.co.kr/images/color2.gif" style='border:1px solid white;' width="17" height="17" color='#EF636D' onclick="set_color2(this, '#EF636D')"></td>
                                                                        <td><img src="//img.megafile.co.kr/images/color3.gif" style='border:1px solid white;' width="17" height="17" color='#318CC5' onclick="set_color2(this, '#318CC5')"></td>
                                                                        <td><img src="//img.megafile.co.kr/images/color4.gif" style='border:1px solid white;' width="17" height="17" color='#009333' onclick="set_color2(this, '#009333')"></td>
                                                                        <td><img src="//img.megafile.co.kr/images/color5.gif" style='border:1px solid white;' width="17" height="17" color='#427884' onclick="set_color2(this, '#427884')"></td>
                                                                    </tr>
                                                                </table>
                                                            </td>
                                                            <td align="center" bgcolor="#FFFFFF" style="border-width:0px 1px 1px 0px; border-color:#DDDDDD; border-style:solid;"><input type="checkbox"  name="itemcolorcheck" value=1 id="itemcolorcheck" onclick="checkset('color', this.checked);(this.checked) ? set_color2('', '#940C61') : unset_color2()" style="border:0px"></td>
                                                        </tr>
                                                        <tr style="border:1px solid #DDDDDD;">
                                                            <td align="center" bgcolor="#FFFFFF" style="border-width:0px 1px 1px 1px; border-color:#DDDDDD; border-style:solid;">굵게</td>
                                                            <td align="center" bgcolor="#FFFFFF" style="border-width:0px 1px 1px 0px; border-color:#DDDDDD; border-style:solid;">0</td>
                                                            <td align="center" bgcolor="#FFFFFF" style="border-width:0px 1px 1px 0px; border-color:#DDDDDD; border-style:solid;"><b>가</b></td>
                                                            <td align="center" bgcolor="#FFFFFF" style="border-width:0px 1px 1px 0px; border-color:#DDDDDD; border-style:solid;"><input type="checkbox"  name="itemboldcheck" value=1 id="itemboldcheck" style="border:0px" onclick="checkset('bold', this.checked);"></td>
                                                        </tr>
                                                    </table>
                                                </td>
                                            </tr>
                                        </table>
                                    </td>
                                </tr>
                                
                                <tr>
                                    <td bgcolor="#FAFAFB" width="96" height="30" style="padding-left:14px; border-top-width:0; border-right-width:0; border-bottom-width:1; border-left-width:1; border-top-color:rgb(214,215,220); border-right-color:rgb(230,231,235); border-bottom-color:rgb(214,215,220); border-left-color:rgb(214,215,220); border-top-style:solid; border-right-style:none; border-bottom-style:solid; border-left-style:solid;">
                                        <img src="//img.megafile.co.kr/images/webhard/view/webhard_icon_01.gif" align="absmiddle">&nbsp;&nbsp;파일/폴더
                                    </td>
                                    <td style="padding-left:10px; padding-right:10px; border-top-width:0; border-right-width:1; border-bottom-width:1; border-left-width:0; border-top-color:rgb(214,215,220); border-right-color:rgb(214,215,220); border-bottom-color:rgb(214,215,220); border-left-color:rgb(230,231,235); border-top-style:solid; border-right-style:solid; border-bottom-style:solid; border-left-style:none;">
                                        <table style='margin-top:3px; margin-bottom:3px;' width="100%" border="0" cellpadding="0" cellspacing="0">
                                            <tr>
                                                <td>
                                                    <table border="0" cellpadding="0" cellspacing="0">
                                                        <tr>
                                                            <td>
                                                                <table border="0" cellspacing="0" cellpadding="0">
                                                                    <tr height="20" id="btnSelect" style="cursor: pointer;">
                                                                        <td width="5" id="FileBrowser1" background="//img.megafile.co.kr/images/button/button20_06_01.gif"></td>
                                                                        <!--id="FileBrowser2"	style="padding-top:3px;" -->
                                                                        <td width="60" id="FileBrowser2" align="center" background="//img.megafile.co.kr/images/button/button20_06_02.gif"><span style="font-size:11px;">파일/폴더</span></td>
                                                                        <td width="5" id="FileBrowser3" background="//img.megafile.co.kr/images/button/button20_06_03.gif"></td>
                                                                    </tr>
                                                                </table>
                                                            </td>
                                                        </tr>
                                                    </table>
                                                </td>
                                                <td align="right">
                                                    <table border="0" cellpadding="0" cellspacing="0">
                                                        <tr>
                                                            <td>
                                                                <table border="0" cellspacing="0" cellpadding="0">
                                                                    <tr height="20" id="btnDelItem" style="cursor:pointer;">
                                                                        <td width="5" id="DelAll1" background="//img.megafile.co.kr/images/button/button20_06_01.gif"></td>
                                                                        <!--id="FileBrowser2"	style="padding-top:3px;" -->
                                                                        <td width="60" id="DelAll2"  align="center" background="//img.megafile.co.kr/images/button/button20_06_02.gif"><span style="font-size:11px;"><font color="#bb3d62"
                                                                        >선택 삭제</font></span></td>
                                                                        <td width="5" id="DelAll3" background="//img.megafile.co.kr/images/button/button20_06_03.gif"></td>
                                                                    </tr>
                                                                </table>
                                                            </td>
                                                        </tr>
                                                    </table>
                                                </td>
                                            </tr>
                                        </table>
                                        <!--<select class=INPUT name=launcherlist id=launcherlist size=5 style='width:100%;height:80px;'></select>-->
                                        <div style="width:100%; /*height:100px;*/ border:solid 1px #c2c2c2;">
                                            <ul id="upload_file_list" style="list-style:none; padding-left:5px;"></ul>
                                        </div>
                                    </td>
                                </tr>
                                <tr>
                                    <td bgcolor="#FAFAFB" width="96" height="30" style="padding-left:14px; border-top-width:0; border-right-width:0; border-bottom-width:1; border-left-width:1; border-top-color:rgb(214,215,220); border-right-color:rgb(230,231,235); border-bottom-color:rgb(214,215,220); border-left-color:rgb(214,215,220); border-top-style:solid; border-right-style:none; border-bottom-style:solid; border-left-style:solid;">
                                        <img src="//img.megafile.co.kr/images/webhard/view/webhard_icon_01.gif" align="absmiddle">&nbsp;&nbsp;분 류
                                    </td>
                                    <td style="padding-left:10px; padding-right:10px; border-top-width:0; border-right-width:1; border-bottom-width:1; border-left-width:0; border-top-color:rgb(214,215,220); border-right-color:rgb(214,215,220); border-bottom-color:rgb(214,215,220); border-left-color:rgb(230,231,235); border-top-style:solid; border-right-style:solid; border-bottom-style:solid; border-left-style:none;">
                                        <table width=100% border="0" cellpadding="0" cellspacing="0">
                                            <tr>
                                                <td>
                                                    <select class=INPUT name=category id=category onchange="change_category(this.value);set_totalsize();"  style="width:80px;height: 20px;">
                                                        <option value=''>대분류</option>
                                                        
                                                        <option value='1' style="padding: 5px 10px">영화</option>
                                                        
                                                        <option value='2' style="padding: 5px 10px">드라마</option>
                                                        
                                                        <option value='3' style="padding: 5px 10px">동영상</option>
                                                        
                                                        <option value='4' style="padding: 5px 10px">게임</option>
                                                        
                                                        <option value='5' style="padding: 5px 10px">애니</option>
                                                        
                                                        <option value='6' style="padding: 5px 10px">유틸</option>
                                                        
                                                        <option value='9' style="padding: 5px 10px">만화</option>
                                                        
                                                        <option value='12' style="padding: 5px 10px">문서</option>
                                                        
                                                        <option value='14' style="padding: 5px 10px">기타</option>
                                                        
                                                        <option value='15' style="padding: 5px 10px">성인</option>
                                                        
                                                    </select>
                                                    <select class=INPUT name=subcategory id=subcategory onchange="subCategoryCheck(this.value);change_category_sub(this.value);" style="width: 100px;height: 20px;">
                                                        <option value=''>소분류</option>
                                                        
                                                    </select>
                                                    &nbsp;
                                                    <input name=megabox type=hidden>
                                                    <input type='hidden' name='serverip' value=''>
                                                </td>
                                            </tr>
                                        </table>
                                    </td>
                                </tr>
                                <tr id='subcategory_2' style="display:none;">
                                    <td bgcolor="#FAFAFB" width="96" height="30" style="padding-left:14px; border-top-width:0; border-right-width:0; border-bottom-width:1; border-left-width:1; border-top-color:rgb(214,215,220); border-right-color:rgb(230,231,235); border-bottom-color:rgb(214,215,220); border-left-color:rgb(214,215,220); border-top-style:solid; border-right-style:none; border-bottom-style:solid; border-left-style:solid;">
                                        <img src="//img.megafile.co.kr/images/webhard/view/webhard_icon_01.gif" align="absmiddle">&nbsp;&nbsp;소분류2
                                    </td>
                                    <td style="padding-left:10px; padding-right:10px; border-top-width:0; border-right-width:1; border-bottom-width:1; border-left-width:0; border-top-color:rgb(214,215,220); border-right-color:rgb(214,215,220); border-bottom-color:rgb(214,215,220); border-left-color:rgb(230,231,235); border-top-style:solid; border-right-style:solid; border-bottom-style:solid; border-left-style:none;">
                                        <table width=100% border="0" cellpadding="0" cellspacing="0">
                                            <tr>
                                                <td>
                                                    <select class=INPUT name=subcategory2 id=subcategory2>
                                                        <option value=''>소분류2</option>
                                                        
                                                    </select>
                                                    &nbsp; <font color='red'>* 2차 소분류</font> : 등록 컨텐츠가 2차 소분류에 추가로 보여지게 됩니다.
                                                </td>
                                            </tr>
                                        </table>
                                    </td>
                                </tr>
                                <tr id='megaboxOpen' style="display:none;">
                                    <td bgcolor="#FAFAFB" width="96" height="30" style="padding-left:14px; border-top-width:0; border-right-width:0; border-bottom-width:1; border-left-width:1; border-top-color:rgb(214,215,220); border-right-color:rgb(230,231,235); border-bottom-color:rgb(214,215,220); border-left-color:rgb(214,215,220); border-top-style:solid; border-right-style:none; border-bottom-style:solid; border-left-style:solid;">
                                        <img src="//img.megafile.co.kr/images/webhard/view/webhard_icon_01.gif" align="absmiddle">&nbsp;&nbsp;공개여부
                                    </td>
                                    <td style="padding-left:10px; padding-right:10px; border-top-width:0; border-right-width:1; border-bottom-width:1; border-left-width:0; border-top-color:rgb(214,215,220); border-right-color:rgb(214,215,220); border-bottom-color:rgb(214,215,220); border-left-color:rgb(230,231,235); border-top-style:solid; border-right-style:solid; border-bottom-style:solid; border-left-style:none;"><input type="radio" name="megaboxtype" value="1" checked> 모두 공개 <input type="radio" name="megaboxtype" value="2"> 일촌 공개</td>
                                </tr>

                                
                                            
                                            <option value=''></option>
                                            
                                            
                                <input type="hidden" name="megabox_link" value="">
                                <tr>
                                    <td bgcolor="#FAFAFB" width="96" height="30" style="padding-left:14px; border-top-width:0; border-right-width:0; border-bottom-width:1; border-left-width:1; border-top-color:rgb(214,215,220); border-right-color:rgb(230,231,235); border-bottom-color:rgb(214,215,220); border-left-color:rgb(214,215,220); border-top-style:solid; border-right-style:none; border-bottom-style:solid; border-left-style:solid;">
                                        <img src="//img.megafile.co.kr/images/webhard/view/webhard_icon_01.gif" align="absmiddle">&nbsp;&nbsp;캐 시
                                    </td>
                                    <td style="padding:0px; border-top-width:0; border-right-width:1; border-bottom-width:1; border-left-width:0; border-top-color:rgb(214,215,220); border-right-color:rgb(214,215,220); border-bottom-color:rgb(214,215,220); border-left-color:rgb(230,231,235); border-top-style:solid; border-right-style:solid; border-bottom-style:solid; border-left-style:none;">
                                        <table border="0" width="100%" height="100%" cellpadding="0" cellspacing="0" style="padding:0px;">
                                            <tr>
                                                <td style="padding-left:10px; border-style:solid; border-width:0px 1px 0px 0px; border-color:#d6d7dc;">
                                                    <span id="cash">0</span><input type="text" name="cashprice" id="cashprice" style="width:40; text-align:right; display:none;" maxLength="5" onBlur="cashpriceCheck()"> 캐시
                                                </td>
                                                <td bgcolor="#FAFAFB" width="96" style="padding-left:14px;">
                                                    <img src="//img.megafile.co.kr/images/webhard/view/webhard_icon_01.gif" align="absmiddle">&nbsp;&nbsp;파일용량
                                                </td>
                                                <td width="45%" style="padding-left:10px; ">
                                                    <span id=tsize>0 Byte</span>
                                                </td>
                                            </tr>
                                        </table>
                                    </td>
                                </tr>
                            </table>
                            <table id='megaboxForm' style="display:none;">
                                <div style="position:relative;top:0px; left:0px; z-index:2;">
                                    <div id='megabox_msg' style="display:none; position:absolute; left:310; top:15; z-index:1;">
                                        (가로780px 세로120px 이하로 올려주세요)
                                    </div>
                                </div>
                                <tr>
                                    <td>
                                        <textarea name="content2" id="content2"></textarea>
                                        <script>
                                            var ed = new easyEditor("content2");
                                            ed.cfg.width = "780px";
                                            ed.cfg.Btn = ["font","size","bar","bold","color","hilite","bar","source","bar","upload_image"];
                                            ed.init();
                                        </script>
                                    </td>
                                </tr>
                            </table>
                        </td>
                        <td background="//img.megafile.co.kr/images/webhard/view/webhard_table_04.gif" width="5"></td>
                    </tr>
                    <tr>
                        <td background="//img.megafile.co.kr/images/webhard/view/webhard_table_07.gif" width="5" height="5"></td>
                        <td background="//img.megafile.co.kr/images/webhard/view/webhard_table_06.gif" height="5"></td>
                        <td background="//img.megafile.co.kr/images/webhard/view/webhard_table_05.gif" width="5" height="5"></td>
                    </tr>
                    <tr>
                        <td height='7' colspan=3 bgcolor='#ffffff'></td>
                    </tr>
                    <tr>
                        <td background="//img.megafile.co.kr/images/webhard/view/webhard_table_01.gif" width="5" height="5"></td>
                        <td background="//img.megafile.co.kr/images/webhard/view/webhard_table_02.gif" height="5"></td>
                        <td background="//img.megafile.co.kr/images/webhard/view/webhard_table_03.gif" width="5" height="5"></td>
                    </tr>
                    <tr>
                        <td background="//img.megafile.co.kr/images/webhard/view/webhard_table_08.gif" width="5"></td>
                        <td align="center">
                            <textarea name="content" id="content" style="width:780px; height:400px; display:none;"></textarea><input type="hidden" name="hiddenfilelist" id="hiddenfilelist" value="">
                        </td>
                        <td background="//img.megafile.co.kr/images/webhard/view/webhard_table_04.gif" width="5"></td>
                    </tr>
                    <tr>
                        <td background="//img.megafile.co.kr/images/webhard/view/webhard_table_07.gif" width="5" height="5"></td>
                        <td background="//img.megafile.co.kr/images/webhard/view/webhard_table_06.gif" height="5"></td>
                        <td background="//img.megafile.co.kr/images/webhard/view/webhard_table_05.gif" width="5" height="5"></td>
                    </tr>
                </table>
                <table border="0" cellspacing="0" cellpadding="0">
                    <tr>
                        <td	height="50"	align="center">
                            <table id="btnSave" border="0" cellspacing="0" cellpadding="0" height="32">
                                <tr onclick="check_form();return false;" style="cursor:hand">
                                    <td width="5" background="//img.megafile.co.kr/images/button/button_01_01.gif"></td>
                                    <td width="106" align="center" background="//img.megafile.co.kr/images/button/button_01_02.gif"><font color="white"><b>자료올리기</b></font></td>
                                    <td width="5" background="//img.megafile.co.kr/images/button/button_01_03.gif"></td>
                                </tr>
                            </table>

                            <table id="btnProgress" style="display:none;" border="0" cellspacing="0" cellpadding="0" height="32">
                                <tr>
                                    <td width="5" background="//img.megafile.co.kr/images/button/button_07_01.gif"></td>
                                    <td width="106" align="center" background="//img.megafile.co.kr/images/button/button_07_02.gif"><font color="white"><b>등록중</b></font></td>
                                    <td width="5" background="//img.megafile.co.kr/images/button/button_07_03.gif"></td>
                                </tr>
                            </table>
                        </td>
                        <td width="15">
                        </td>
                        <td	align="center">
                            <table border="0" cellspacing="0" cellpadding="0" height="32">
                                <tr onclick="self.close();return false;" style="cursor:hand">
                                    <td width="5" background="//img.megafile.co.kr/images/button/button_05_01.gif"></td>
                                    <td width="106" align="center" background="//img.megafile.co.kr/images/button/button_05_02.gif"><font color="#4B60A4"><b>취 소</b></font></td>
                                    <td width="5" background="//img.megafile.co.kr/images/button/button_05_03.gif"></td>
                                </tr>
                            </table>
                        </td>
                    </tr>
                </table>
            </td>
        </tr>
    </table>
</form>
<!-- NaverEditor 설정 -->
<script>
    var oEditors = [];
    nhn.husky.EZCreator.createInIFrame({
        oAppRef: oEditors,
        elPlaceHolder: "content",
        sSkinURI: "../editor/SEditorSkin.html",
        fCreator: "createSEditorInIFrame"
    });

    function insert_image(image)
    {
        sHTML = '<CENTER><IMG style="MARGIN-BOTTOM: 20px" src="' + image + '"></CENTER>';
        oEditors.getById["content"].exec("PASTE_HTML", [sHTML]);
    }

    function showHTML(){
        alert(oEditors.getById["content"].getIR());
    }

    function _onSubmit(elClicked){
        // 에디터의 내용을 에디터 생성시에 사용했던 textarea에 넣어 줍니다.
        oEditors.getById["content"].exec("UPDATE_IR_FIELD", []);

        // 에디터의 내용에 대한 값 검증은 이곳에서 document.getElementById("ir1").value를 이용해서 처리하면 됩니다.
        try{
            elClicked.form.submit();
        }catch(e){}
    }
</script>

<div id='adultlayer' style="width:530px; position:absolute; top:100px; left:170px; border:solid 1px #BFBFBF; background-color:#ffffff; text-align:center; display:block;">
    <table border="0" cellpadding="0" cellspacing="0" width="100%" background="//img.megafile.co.kr/images/webhard/view/webhard_bar_02.gif">
        <tr>
            <td background="//img.megafile.co.kr/images/webhard/view/webhard_bar_01.gif" width="10" height="45"></td>
            <td width="20"></td>
            <td width="106" background="//img.megafile.co.kr/images/table/bar_bg02_write_layer.gif"></td>
            <td>&nbsp;</td>
            <td width="120" background="//img.megafile.co.kr/images/webhard/view/webhard_bar_04.gif"></td>
            <td width="10" background="//img.megafile.co.kr/images/webhard/view/webhard_bar_05.gif" height="45"></td>
        </tr>
    </table>
    <div style="width:500px; margin: 10px auto; padding:10px 0; border:solid 4px #f2f3f5;">
        <table border="0" cellpadding="0" cellspacing="0" width="460" style="margin:10px auto; font-weight:bold;">
            <tr height="30">
                <td style="width:100%; color:#2a4584; text-align:center;" bgcolor="f1f6fc">업로드시 유의사항</td>
            </tr>
        </table>
        <table width="92%" border="0" cellpadding="0" cellspacing="0" width="450" style="margin:10px auto; font-weight:bold;">
            <tr height="25"><td>1. 성행위를 직접 묘사하거나 허용되지 않는 신체부위의 노출에 관한 이미지(모자이크 포함)</td></tr>
            <tr height="25"><td>2. 제목, 등록정보, 파일명 등에 욕설 입력</td></tr>
            <tr height="25"><td>3. 은밀한 신체부위 등의 저속한 단어 입력</td></tr>
            <tr height="25"><td>4. 제목에 일본어 표기</td></tr>
            <tr height="25"><td>5. 연예인 합성사진 </td></tr>
            <tr height="25"><td>6. 미성년자가 명백한 영상물이거나 미성년자를 지칭하는 단어 입력</td></tr>
            <tr height="25"><td>7. 그외 메가파일 규정에 어긋나는 컨텐츠</td></tr>
            <tr height="25"><td style="padding-bottom:5px;">8. 성인 리벤지·몰카 등의 불법 성인 영상물을 제작.배포.소지한자는 형사처벌 대상에 포함될 수 있습니다.</td></tr>
            <tr height="25"><td>9. 몰카 등 불법 촬영물을 웹하드에서 업/다운로드 하는 것은  관련 법률에 근거하여 처벌 받을 수 있습니다.</td></tr>
        </table>
    </div>
    <div style="width:92%; margin:10px auto; text-align:left; line-height:180%;">
        <img src="//img.megafile.co.kr/images/ver2/dot/dot_07.gif" align="absmiddle">
        상위 항목 외에 공지사항의 불법 음란 컨텐츠 등록 시 유의사항에 결여되는 컨텐츠는 발견 즉시 삭제됨을 미리 알려드립니다.<br>
        <img src="//img.megafile.co.kr/images/ver2/dot/dot_07.gif" align="absmiddle">
        아동ㆍ청소년이용음란물을 제작ㆍ배포ㆍ소지한 자는 「아동ㆍ청소년의 성보호에 관한 법률」 제11조에 따라 형사처벌을 받을 수 있습니다.<br>
        <img src="//img.megafile.co.kr/images/ver2/dot/dot_07.gif" align="absmiddle">
        <b>불법촬영물 등을 게재할 경우 전기통신사업법 제22조의 5 제1항, 3항, 5항에 따라 삭제 및 접속차단 등의 조치가 취해질 수 있으며, 관련 법률에 따라 처벌받을 수 있습니다.</b>
    </div>
    <div style="margin:30px 0px 30px 0px;;">
        <img src="//img.megafile.co.kr/images/ver2/bt/continue_bt.gif" style="cursor:pointer;" onclick="closeLayer();">
        <a href="javascript:self.close();"><img src="//img.megafile.co.kr/images/ver2/bt/cancel_03_bt.gif"></a>
    </div>
    <div style="text-align:right; padding:0px 5px 2px 0px;">
        <img src="//img.megafile.co.kr/images/ver2/bt/noview_day_bt.gif" style="cursor:pointer;" onclick="setCookie('adultlayerview4', 'done', '1');">
        <img src="//img.megafile.co.kr/images/ver2/bt/noview_always_bt.gif" style="cursor:pointer;" onclick="setCookie('adultlayerview4', 'done', '365');">
    </div>
</div>

<script>
    function closeLayer()
    {
        document.getElementById('adultlayer').style.display = 'none';
        document.getElementById('writeform').className = '';
        document.getElementById('writebody').className = '';
    }

    function setCookie(c_name,value,exdays)
    {
        var exdate=new Date();
        exdate.setDate(exdate.getDate() + exdays);
        var c_value=escape(value) + ((exdays==null) ? "" : "; expires="+exdate.toUTCString());
        document.cookie=c_name + "=" + c_value;
        closeLayer();
    }

    function getCookie( name )
    {
        var nameOfCookie = name + "=";
        var x = 0;
        while ( x <= document.cookie.length )
        {
            var y = (x+nameOfCookie.length);
            if ( document.cookie.substring( x, y ) == nameOfCookie )
            {
                if ( (endOfCookie=document.cookie.indexOf( ";", y )) == -1 ) endOfCookie = document.cookie.length;
                return unescape( document.cookie.substring( y, endOfCookie ) );
            }
            x = document.cookie.indexOf( " ", x ) + 1;
            if ( x == 0 ) break;
        }
        return "";
    }

    if ( getCookie( "adultlayerview4" ) == "done" && 'block'=='block' )
    {
        closeLayer();
    }
    else
    {
        closeLayer();

        document.getElementById('adultlayer').style.display = 'block';
        document.getElementById('writeform').className = 'blind';
        document.getElementById('writebody').className = 'bodybg';
    }
</script>

<style>
    .bodybg{background:url(//img.megafile.co.kr/images/ver2/front/webhard_write_sample.jpg);}
    .blind{overflow:hidden; position:absolute; left:0; top:-1050px; }
</style>

<!--<style>
    .download_pro.on
    {
        display: none;
    }
    .download_pro .content
    {
        width: 550px;
        position: absolute;
        top: 50%;
        left: 50%;
        transform: translate(-50%,-50%);
        z-index: 10000;
    }
    .download_pro >.dim {z-index: 9999}

    .down_pro_btn{
        position: absolute;
        bottom: 30px;
        left: 50%;
        transform: translate(-50%, -50%);
        cursor: pointer;
        border-radius: 10px;
        border: 0px;
    }

    .dim {
        position: fixed;
        left: 0;
        top: 0;
        bottom:0;
        right:0;
        background: rgba(0, 0, 0, 0.5);
        z-index:1000;
    }
</style>-->

<!--  수동프로그램 다운로드 팝업-->
<!--<div class="download_pro on">
    <div class="content">
        <img class="main-img" src="//img.megafile.co.kr/newnew_img/2021/popup/recipient/download_pro.png" alt="">
        <button class="down_pro_btn">
            <img src="//img.megafile.co.kr/newnew_img/2021/popup/recipient/download_button.png" alt="">
        </button>
    </div>
    <div class="dim"></div>
</div>-->

<!--<script>
    $('.down_pro_btn').click(function (){
        setTimeout('close_notice_layer()', 15000);

        document.location.href='/webhard/update/ManualInstall.php';

        var sparams = {"n_page":"write_new"};

        $.ajax({
            url				: "ajax_install_notice.php",
            method          : "POST",
            cache			: false,
            data			: sparams,
            timeout		    : 3000,
            error : function(){
                alert('[설치 실패] - 잠시 후 다시 시도해주세요.');
                return false;
            },
            success : function(data){
                switch(data){
                    case "FAIL" :
                        alert("[설치 실패] - 잠시 후 다시 시도해주세요.");
                        break;
                    case "OK" :
                        alert("프로그램 설치 후 이용해 주시기 바랍니다.\n이용에 불편을 드려 죄송합니다.");
                        break;
                    case "notLogin" :
                        alert("로그인 이후에 설치 가능합니다.");
                        break;
                    default:
                        alert("[설치 실패] - 잠시 후 다시 시도해주세요.");
                        break;
                }
                return false;
            }
        });
    });

    function close_notice_layer(){
        $('.download_pro').addClass('on');
        $('.dim').css('display', 'none');
        document.location.reload();
    }
</script>-->

</body>
</html>