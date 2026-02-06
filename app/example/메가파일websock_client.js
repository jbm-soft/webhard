/**
 * Created by Administrator on 2015-08-02.
 */
//include("https://cdn.socket.io/socket.io-1.3.5.js");
include("https://cdnjs.cloudflare.com/ajax/libs/socket.io/2.3.0/socket.io.js");

var g_Socket = "";
var g_isHTML5 = true;
var g_vConnStr = "";
var g_mapCallbackFunc =  new Object();
var g_Port = 0;
var g_vTryCnt = 0;
var  MAX_TRY_CNT  = 1;

var param = '';
var param_jp = '';

var install_stream_called = false;

function download_start(second_run) {
    if(!g_Socket) {
        connect('127.0.0.1',54700,'websock_connect_result', second_run);
    } else {
        set_action('connected'              ,'websock_connected');
        set_action('down_start_result'      ,'websock_down_start_result');
        send_data('start_down',{'servicecode':'1','e_data':param},{'servicecode':'1','e_data':param_jp});
    }
}

function stream_start(second_run) {
    if(!g_Socket) {
        connect('127.0.0.1',54700,'websock_connect_stream_result', second_run);
    } else {
        install_stream_called = false;
        set_action('up_start_result', 'handle_up_start_result');
        send_data('start_stream',{'servicecode':'1','e_data':param},{'servicecode':'1','e_data':param_jp});
        
        setTimeout(function() {
            if (!install_stream_called) {
                install_stream_called = true;
                install_stream();
            }
        }, 6000);
    }
}

function websock_connect_result(v_bResult, v_Port, v_Stop)
{
    if(!v_bResult)
    {
       if(v_Stop)
       {
           alert(LuncherString.url);
           old_run(LuncherString.url);
           return;
       }
    }
    else
    {
        set_action('connected'              ,'websock_connected');
        set_action('down_start_result'      ,'websock_down_start_result');
        send_data('start_down',{'servicecode':'1','e_data':param},{'servicecode':'1','e_data':param_jp});
    }
}

function websock_connect_stream_result(v_bResult, v_Port, v_Stop)
{
    if(!v_bResult)
    {
       if(v_Stop)
       {
           alert(LuncherString.url);
           old_run(LuncherString.url);
           return;
       }
    }
    else
    {
        install_stream_called = false;
        set_action('up_start_result', 'handle_up_start_result');
        send_data('start_stream',{'servicecode':'1','e_data':param},{'servicecode':'1','e_data':param_jp});
        
        setTimeout(function() {
            if (!install_stream_called) {
                install_stream_called = true;
                install_stream();
            }
        }, 6000);
    }
}

function websock_connected(v_Data)
{
    //console.log(v_Data)
    ////////// connect ok ////////////////
    //alert("connected");
    

}

function websock_down_start_result(v_Data)
{
    var vRecvData = JSON.parse(v_Data);
    //console.log(vRecvData);
    
    if( typeof vRecvData.mac !="undefined" )
    {
            setCookie("m_sess", vRecvData.mac, 1, "/");
    }
    if(vRecvData.result != "ok")
    {
        alert("start failed");
    }
}

function handle_up_start_result(v_Data) {
    if (install_stream_called) return;
    
    var result = JSON.parse(v_Data);
    
    if(result.result == 'ok') {
        install_stream_called = true;
    } else if(result.result === 'failed') { 
        install_stream_called = true;
        install_stream();
    } else {
        install_stream_called = true;
        install_stream();
    }
}

function connect(v_IP, v_Port, v_fnConnRes, v_second) {
    g_vConnStr = 'http://' + v_IP + ':' + v_Port;
    
    var fn = window[v_fnConnRes];
    var fn2 = window[v_second];
    g_Port = v_Port;

    $.browserType.init();


    if (common_getVersionOfIE() <= 9
            ||  $.browserType.isSafari() == true
            ||  $.browserType.isUnsupportChorme()   )
    {


        ajaxSend(g_vConnStr,"GET","method=connect" , "jsonp_callback", "jsonp", "" );
        g_isHTML5 = false;



    } else // HTML5
    {
        try_num = 2;
        error_num = 0;
        
        g_Socket = io.connect(g_vConnStr, {transports: ['websocket'],'reconnection': true,'reconnectionAttempts': try_num, 'reconnectionDelay': 300, 'forceNew':true});

        g_Socket.on('connect', function (e) {
            if (typeof fn == "function")
                fn(true,0,0);
        });

        g_Socket.on('disconnect', function() {
            g_Socket = "";
        });

        g_Socket.on('connect_error', function (e) {
            error_num++;
            
            if(error_num >= (try_num + 1)) {
                if (typeof fn2 == "function") {
                    //var p = JSON.parse(LuncherString)
                    //fn2(LuncherString.url);
                    $.post( "install.php" , function( data ){ $("body").empty().html( data );   });
                }
            }
            /*
            var bStop  = (++ g_vTryCnt  > MAX_TRY_CNT);

            if (typeof fn == "function")
                fn( false,g_Port,bStop);
            */
        });
    }
}

function set_error(v_fnErr)
{
    if(g_Socket == "") return;

    g_Socket.on('error',function(err){
        var fn = window[v_fnErr];
        if( typeof fn == "function")
        {
            fn(err);
        }
    });

}

function set_action(v_action, v_fn)
{
    if(g_isHTML5)
    {
        if (g_Socket == "") return;
        g_Socket.on(v_action, function (vData) {
            var fn = window[v_fn];
            if (typeof fn == "function") {
                fn(vData);
            }
        });
    }else // less then ie9
    {
        set_callback(v_action,v_fn);
    }
}

function send_data(v_cmd,v_Data,v_Data_jp)
{
    if(g_isHTML5) {
        g_Socket.emit(v_cmd,v_Data);
    } else {
        ajaxSend(g_vConnStr,"GET","method=" + v_cmd + "&data=" + JSON.stringify(v_Data_jp), "jsonp_callback", "jsonp", "" );
        __is_dodownload = false;
    }
    param = "";
    param_jp = "";

}

function jsonp_callback(v_Result, v_Data)
{
    var vAction     = v_Data["result"];
    var vData       = v_Data["data"];

    var fn = window[get_callback(vAction)];

    if (typeof fn != "function") return;

    if(vData != undefined)
    {
        vData = JSON.stringify(vData);
    }
    fn(vData);
}

function set_callback(v_action, v_fn)
{
    g_mapCallbackFunc[v_action] = v_fn;
}

function get_callback(v_action)
{
    return g_mapCallbackFunc[v_action];
}

