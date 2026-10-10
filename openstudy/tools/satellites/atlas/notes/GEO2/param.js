//添加加载等待图标
var winwidth=$(window).width();
var winheight=$(window).height();

var LANGUAGE_EN = $("#PageInfo").hasClass("en");

var IN_DEVE_MODE = false; // 生产环境 false，本地开发环境 true
var HOST_URL = IN_DEVE_MODE ? "/nsmc/" : "//data.nsmc.org.cn/NSMCAPI/";
var FILE_SERVER_URL = "img.nsmc.org.cn";
function fixFileURL(s) {
    var sf = s;
    if (s.indexOf("nsmc.org.cn") < 0) {
        sf = FILE_SERVER_URL + s;
    }
    sf = sf.replace("file.nsmc.org.cn", FILE_SERVER_URL);
    return sf;
}

//只有符合特定格式的文件才能绘制成甘特图
var LIST_SATELLITE_HAS_GANTT = ["FY4A", "FY4B"];
var LIST_INSTRUMENT_HAS_GANTT = ['AGRI','GIIRS','LMI','GHI'];
function checkGantt(sat, type) {
    return LIST_SATELLITE_HAS_GANTT.find(ele => ele === sat) && type.indexOf("TimeTable") >= 0;
}
function checkFY2TimeTable(sat, type) {
    return sat.indexOf("FY2") >= 0 && type.indexOf("TTB") >= 0;
}
function getInstrument(s) {
    var instrumentcode = "";
    if(s!=null){
        for(var i=0;i<LIST_INSTRUMENT_HAS_GANTT.length;i++){
            if(s.indexOf(LIST_INSTRUMENT_HAS_GANTT[i]) >= 0){
                instrumentcode = LIST_INSTRUMENT_HAS_GANTT[i];
                break;
            }
        }
    }
    return instrumentcode;
}

//查找表格总条数
function countTableItem(Params){
    var hint;
    var sName = $(".satelliteSpecies input:checked").val();
    var tValue = $(".paramSpecies input:checked").val();
    var tName = $(".paramSpecies input:checked").data("express");
    if(tValue == "CAL"){
        return;
    }

    $.ajax({
        url: HOST_URL + "v1/nsmc/operation/parameter/count",
        type:"get",
        dataType:"json",
        data:Params,
        success:function(result){
            var resource=result.resource;
            //加载分页页码
            addPagenation(Params,resource);
            if (!resource || resource == 0) {
                var sHint = "";
                if (LANGUAGE_EN) {
                    sHint = "No file found:&nbsp;";
                } else {
                    sHint = "暂无该类数据:&nbsp;";
                }
                hint = sHint + sName + tName;
                $("#j-notice").html(hint);
                $("#j-notice").show();
                $("#j-choosetime").hide();
                $(".pageDisplay").hide();
            } else {
                $("#j-notice").hide();
                if(Params.userType == "OneLine"){
                    $("#j-choosetime").hide();
                }else {
                    $("#j-choosetime").show();
                }
                $(".pageDisplay").show();
            }
        },
        error:function(e){
            console.log(e);
        }
    });
}

// 组装选项
function getInstrumentList() {
    var instList = [];
    var sate = $(":radio[name='optionsSatellite']:checked").val();
    $(":checkbox[name='optionsInstrument']:checked").each(function(){
        switch (sate) {
        case "FY4A":
            if (["AGRI", "GIIRS", "LMI"].indexOf($(this).val()) > -1 ) {
                instList.push($(this).val());
            }
            break;
        case "FY4B":
            if (["AGRI", "GIIRS", "GHI"].indexOf($(this).val()) > -1) {
                instList.push($(this).val());
            }
            break;
        }
    });
    var result="";
    for (var i=0; i<instList.length; ++i) {
        result += instList[i];
        if (i < instList.length-1) {
            result += ";";
        }
        
    }
    return result;
}

function rearrangeOptions(sate, instr, parameter){
    if(sate!=null){
        $(":radio[name='optionsSatellite']").each(function(){
            if (sate.indexOf($(this).val()) > -1) {
                $(this).attr('checked','true');
                return false;
            }
        });
        toggleInstruments();
    }
    if(instr!=null){
        $(":checkbox[name='optionsInstrument']").each(function(){
            if (instr.indexOf($(this).val()) > -1) {
                $(this).attr('checked','true');
                return false;
            } else {
                $(this).attr('checked','false');
            }
        });
    }
    if(parameter!=null){
        $(":radio[name='optionsType']").each(function(){
            if (parameter.indexOf($(this).val()) > -1) {
                $(this).attr('checked','true');
                return false;
            }
        });
    }
}

function chooseSatellite(sate) {
    var param = $(":radio[name='optionsType']:checked").val();
    if(param != "CAL"){
        rearrangeOptions(sate, "", param);
    }
}

function chooseParamSpecies(){
    var param = $(":radio[name='optionsType']:checked").val();
    if(param == "CAL"){
        $(".instrumentSpecies").hide();
    }else {
        toggleInstruments();
    }
}

function toggleInstruments() {
    switch ( $(":radio[name='optionsSatellite']:checked").val() ) {
    case "FY4A":
        $("#u-GHI").hide();
        $("#u-LMI").show();
        $(".instrumentSpecies").show();
        break;
    case "FY4B":
        $("#u-GHI").show();
        $("#u-LMI").hide();
        $(".instrumentSpecies").show();
        break;
    default:
        $(".instrumentSpecies").hide();
    }
}

//加载分页页码
function addPagenation(Params,resourceLength){
        var str_first, str_prev, str_next, str_last;
        $("#fileNum").text(resourceLength);
        var numPage=10;//每页显示数据条数
        var page=Math.ceil(resourceLength/numPage);//页码数
        var visiPages=1;  //可见页码
        if(page<=4){
            visiPages=page;
        }else if(page>4){
            visiPages=4;
        }
        if(page==0){
            page=1;
        }
        if (LANGUAGE_EN) {
            str_first = "First";
            str_prev = "Previous";
            str_next = "Next";
            str_last = "Last";
        } else {
            str_first = "首页";
            str_prev = "上一页";
            str_next = "下一页";
            str_last = "末页";
        }
        
        //加载分页
        $('#displayThepage').jqPaginator({
            totalPages: page,
            visiblePages: visiPages,
            currentPage: 1,
            first: '<li class="first"><a href="javascript:void(0);">' + str_first + '</a></li>', 
            prev: '<li class="prev"><a href="javascript:void(0);">' + str_prev + '</a></li>', 
            next: '<li class="next"><a href="javascript:void(0);">' + str_next + '</a></li>', 
            last: '<li class="last"><a href="javascript:void(0);">' + str_last + '</a></li>', 
            page: '<li class="page"><a href="javascript:;">{{page}}</a></li>',
            onPageChange: function (num, type) {
                // console.log("当前页码"+num+"   "+page+"   "+visiPages); 
                $(".numListDisplay").show();
                $("#currentPage").text(num+"/"+page);
                $("#numPage").text(numPage);
                if(isCalibration==1){
                    var p1=(num-1)*numPage;
                    var p2=num * numPage-1;
                    if(p2>resourceLength){
                        p2=resourceLength-1;
                    }
                    
                    $("#j-parameter tbody").empty();
                    var option;
                    for(var i=p1;i<=p2;i++){
                        option = '<tr><td><a href='+calibrationArray[i].url+'>'+calibrationArray[i].title
                            +'&nbsp;&nbsp;&nbsp;&nbsp;<span class="fa fa-external-link"></span></a></td><td>';
                        if (LANGUAGE_EN) {
                            option += 'Updated：'+calibrationArray[i].archivedate+'</td></tr>';
                        } else {
                            option += '最新更新时间：'+calibrationArray[i].archivedate+'</td></tr>';
                        }
                        var $option=$(option);
                        $("#j-parameter tbody").append($option); 
                    }
                }else{
                    //添加分页字段
                    Params.startPage=num;
                    //加载表格
                    getParameterTable(Params);
                }
            }
        }); 
}
//加载表格
function getParameterTable(Params){
    $.ajax({
        url: HOST_URL + "v1/nsmc/operation/parameter/info",
        type:"get",
        dataType:"json",
        data:Params,
        //data:{"satelliteCode":satelliteCode,"userType":userType,"startPage":startPage,"endPage":endPage},
        //contentType:"application/json;charset=utf-8",
        success:function(result){
            pushData(result);
        },
        error:function(result){
            console.log(result);
        }
    });
}



//填充数据到表格中
function pushData(result){
    var resource = result.resource;
    $("#j-parameter").show();
    $("#j-parameter tbody").empty();
    var isGantt = checkGantt($(":radio[name='optionsSatellite']:checked").val(), $(":radio[name='optionsType']").val());
    if (isGantt) {
        $("#j-parameter-instr").show();
    } else {
        $("#j-parameter-instr").hide();
    }

    var option="";
    var modelStr="";
    for(var i=0;i<resource.length;i++){
        var urlStr=resource[i].ARCHIVENAME.split(".");
        var fileName=urlStr[0];

        var qvurl = fixFileURL(resource[i].QUICKVIEWFULLURL);
        var instrName = getInstrument(resource[i].PRODUCTIONNAME);

        option += "<tr><td>"+resource[i].SATELLITECODE+"</td>";
        if (isGantt) {
            option += "<td>" + instrName + "</td>";
        }
        option += "<td>"+resource[i].DATATYPECODE+"</td>";
        option += "<td>"+resource[i].ARCHIVENAME+"</td>";
        option += "<td>"+resource[i].DATABEGINDATE+"</td>";
        option += "<td><a type='button' class='btn btn-primary' style='color:white;' target='_blank' rel='noopenner noreferrer' download='"
        option += resource[i].ARCHIVENAME+"' href='//" + qvurl + "'><span class='fa fa-download'></span></a></td>";

        if (isGantt) {
            option += "<td><a type='button'  class='btn btn-primary fileGantt'";
        } else {
            option += "<td><a type='button'  class='btn btn-primary fileDetail'";
        }
        option += " data-title='" + resource[i].DATATYPECODE + "'";
        option += " data-filenamedate='"+resource[i].DATABEGINDATE+"'" 
            + " data-satellitecode='"+resource[i].SATELLITECODE+"'" 
            + " data-archivename='"+resource[i].ARCHIVENAME+"'" 
            + " data-instrumentcode='"+instrName+"'" 
            + " data-quickviewurl='//" + qvurl+"'"
            + " style='color:white;'  ><span class='glyphicon glyphicon-eye-open'></span></a></td></tr>";
    }
    $("#j-parameter tbody").append(option); 
    $(".waitIcon").hide();
}

function readUrlFile(urlFile,addEle){
     $.ajax({
        url:urlFile,
        type: "get",
        dataType:"text",
        success:function(result){
            var strText;
            var str;
            strText=result.valueOf().replace(/ +/g,"#");
            str=strText.replace(/\s/g,"*");
            var ipos;
            if(str.indexOf("NO.")>0){
                ipos = str.indexOf("NO.");
            }
            var strnum=str.substring(ipos,str.length);
            var resource=new Array();
            resource=strnum.split('*');
            var option = '<thead><tr>';
            for (var i = 0; i < resource.length; i++) {
                if(resource[i]!=null && resource[i]!=""){
                    var entry = resource[i];
                    var arr = entry.split('#');
                    if(arr[arr.length-1]!=""){
                        arr[arr.length]="";
                    }
                    if (i == 0) {
                        for (var j = 0; j < arr.length; j++) {
                            if(arr[j]!=null &&　arr[j]!=""){
                                var word = arr[j];
                                option = option + '<th>' + word + '</th>';
                            }
                        }
                        option = option + '</tr></thead><tbody>';
                    } else{
                        option = option + '<tr>';
                        for (var j = 0; j < arr.length; j++) {
                            if(arr[j]!=null && arr[j]!=""){
                                var word = arr[j];
                                if (arr[j+1].indexOf("--")==0) {
                                    var count;
                                    if(arr[j] == "Nxxxx"){
                                        arr.pop();
                                        var a = resource[i+1].split("#");
                                        arr.push.apply(arr,a);
                                        if(arr[arr.length-1]!=""){
                                            arr[arr.length]="";
                                        }
                                        i++;
                                    }
                                    for(var k=1;k<20;k++){
                                        if(!isNaN(Number(arr[j]))){
                                            word=word+"&nbsp"+arr[j+1]+"&nbsp"+arr[j+2];
                                            count = 2;
                                            break;
                                        }
                                        if(/[;]/.test(arr[j+k])){
                                            word = word+"&nbsp"+arr[j+k];
                                            count = k;
                                            break;
                                        }
                                        word=word+"&nbsp"+arr[j+k];
                                    }
                                    option = option + '<td colspan="3">' + word + '</td>';
                                    j += count;
                                }else if(word == "(1)" || word == "(2)" || word == "(3)"){
                                    var count;
                                    for (var k=1;k<arr.length-1;k++){
                                        word = word + "&nbsp" + arr[j+k];
                                        count = k;
                                    }
                                    option = option + '<td colspan="6">' + word + '</td>';
                                    j += count;
                                }else if(word =="ABBREVIATION:" || word =="NOTE:"){
                                    option = option + '<td>&nbsp;</td></tr><tr><td colspan="6"><b>' + word + '</b></td>';
                                }else if(word =="GENERATED:" || word =="OPERATOR:"){
                                    option = option + '<td>&nbsp;</td></tr><tr><td><b>' + word + '</b></td>';
                                }else if(word =="OPER.:" || word == "PARA.:"){
                                    option = option + '<td colspan="3">' + word + '</td>';
                                }else if(arr[j] == "AREA" && arr[j+1] == "CODE(x)"){
                                    word = arr[j] + "&nbsp" + arr[j+1];
                                    option = option + '<td>' + word + '</td>';
                                    j++;
                                }else if(arr[j-2] == "AREA" && arr[j-1] == "CODE(x)"){
                                    word = arr[j] + "&nbsp" + arr[j+1];
                                    option = option + '<td colspan="3">' + word + '</td>';
                                    j++;
                                }else {
                                    word=arr[j];
                                    option = option + '<td>' + word + '</td>';
                                }
                            }

                        }
                        option = option + '</tr>';
                    }
                    if (i == resource.length - 1) {
                        option = option + '</tbody>';
                    }
                }
            }
            var $option = $(option);
            $("#fileTable").empty().append($option);
        },
        error:function(result){
            console.log(result);
        }
    });
}



var isCalibration;//判断是否时定标系数查询    0 不是  1是
var calibrationArray;
//搜索按钮点击事件   搜索表格信息  搜索入口
$(function(){
    var dd='<i class="fa fa-spinner fa-spin fa-5x waitIcon" style=" position: fixed;left: '+winwidth/2+'px ;top: '+winheight/2+'px;"></i>';
    $(".icon-loading").append($(dd));
    $.ajax({
        url : HOST_URL + "v1/nsmc/operation/parameter/all",
        type : "get",
        dataType : "json",
        async: false,
        contentType : "application/json;charset=utf-8",
        success : function(result) {
            //数据装载到表格中
            pushData(result);
            
        },
        error : function(result) {

        },
    });
    
    var sate = decodeURI(getQueryStringByName("satellite"));//卫星名称
    var instr = decodeURI(getQueryStringByName("instrument"));//仪器类型
    var parameter = decodeURI(getQueryStringByName("parameter"));//参数类型
    rearrangeOptions(sate, instr, parameter);

    var sateList="";
    sateList=$(".satelliteSpecies input:checked").val();
    var instList = getInstrumentList();
    var paramList="";
    paramList=$(".paramSpecies input:checked").val();

    var Params={};
    Params.satelliteCode=sateList;
    Params.instrumentList=instList;
    Params.userType=paramList;
    searchParameterList(Params);

    searchDataByParameter();
    
    chooseParamSpecies();
});

function searchDataByParameter(){
    var sateList="";
    sateList=$(".satelliteSpecies input:checked").val();
    var instList = getInstrumentList();
    var paramList="";
    paramList=$(".paramSpecies input:checked").val();
    if(paramList == "CAL"){
        var  satellite_series_name = sateList.substring(0,3);
        $("#emergencyTab > div.column").empty();
        $("#emergencyTab").show();
        $("#j-parameter").hide();
        $("#displayPage").hide();
        $("#j-notice").hide();
        $("#j-choosetime").hide();
        getEventData(sateList,satellite_series_name);
    } else {
        var Params={};
        Params.satelliteCode=sateList;
        Params.instrumentList=instList;
        Params.userType=paramList;
        $("#emergencyTab").hide();
        $("#emergencyTable").hide();
        searchParameterList(Params);
    }
}


$("#searchList").click(function(){
    var sateList="";
    sateList=$(".satelliteSpecies input:checked").val();
    var instList = getInstrumentList();
    var paramList="";
    paramList=$(".paramSpecies input:checked").val();
    if(paramList == "CAL"){
        var  satellite_series_name = sateList.substring(0,3);
        $("#emergencyTab > div.column").empty();
        $("#emergencyTab").show();
        $("#j-parameter").hide();
        $("#displayPage").hide();
        $("#j-notice").hide();
        $("#j-choosetime").hide();
        getEventData(sateList,satellite_series_name);
    } else {
        var Params={};
        Params.satelliteCode=sateList;
        Params.instrumentList=instList;
        Params.userType=paramList;
        $("#emergencyTab").hide();
        $("#emergencyTable").hide();
        searchParameterList(Params);
    }
});


function searchParameterList(Params){

    calibrationArray=new Array();
    isCalibration=0;
    
    //var sateList = Params.satelliteCode;
    //var instList = Params.instrumentList;
    //var paramList = Params.userType;
    Params.startPage=1;
    Params.endPage=10;
    
    //查找表格总数据量
    timeParam(Params);
    countTableItem(Params);

}

//初始化开始时间 及 结束时间
function timeParam(Params){
    var end_date="";
    var start_date="";
    $.ajax({
        //async:false, 
        url: HOST_URL + "v1/nsmc/operation/parameter/time",
        type:"get",
        data:Params,
        dataType:"json",
        //data:{"satelliteCode":satelliteCode,"userType":userType},
        //contentType:"application/json;charset=utf-8",
        success:function(result){
            var resource=result.resource;
             if(resource!=null && resource!=""){
                 if(Params.userType == "OneLine"){
                     $(".paramTime").hide();
                 }else {
                     $(".paramTime").show();
                 }
                 end_date = resource[0].DATABEGINDATE;
                 start_date= resource[resource.length-1].DATABEGINDATE;
                 startAndEndTime(start_date,end_date);
             }else{
                 $(".paramTime").hide();
             }
        },
        error:function(e){
            console.log(e);
        }
    });
    
}

function timeOnChange(){
    isCalibration=0;

    var sateList="";
    sateList=$(".satelliteSpecies input:checked").val();
    var paramList="";
    paramList=$(".paramSpecies input:checked").val();
    var instList = getInstrumentList();
    var startTime=$("#startTime").val();
    var endTime=$("#endTime").val();
    
    var Params={};
    Params.satelliteCode=sateList;
    Params.userType=paramList;
    Params.instrumentList=instList;
    Params.startPage=1;
    Params.endPage=10;
    
    Params.startTime=startTime;
    Params.endTime=endTime;
        
    countTableItem(Params);

}

function startAndEndTime(start_date,end_date){
     //laydate.reset();
    // laydate.skin('custom');
     document.getElementById("startTime").value=start_date;
     document.getElementById("endTime").value=end_date;
     var start_time = {    
          elem: '#startTime',
          //format: 'YYYY-MM-DD',
          //min: start_date, //设定最小日期为当前日期
          //max: end_date, //最大日期
          start: start_date,
          lang:LANGUAGE_EN ? 'en':'',
          istime: true,
          istoday: false,
          choose: function(datas){
             //end.min = datas; //开始日选好后，重置结束日的最小日期
            // end.start = datas; //将结束日的初始值设定为开始日
          }
    }
     var end_time = {
          elem: '#endTime',
         // format: 'YYYY-MM-DD',
          lang:LANGUAGE_EN ? 'en':'',
          //min: start_date,
          //max: end_date,
          istime: true,
          istoday: false,
          choose: function(datas){
            //start.max = datas;//结束日选好后，重置开始日的最大日期
          }
    }
    laydate.render(start_time);
    laydate.render(end_time);
}


$("#startTime").click(function(){  
    var end=$("#endTime").val();  
    var obj={  
        elem: '#startTime' ,
            lang:'en'
    }
    end&&(obj.max=end);  
    laydate.render(obj);  
});  
$("#endTime").click(function(){  
    var start=$("#startTime").val();  
    var obj={  
        elem: '#endTime'  
    }
    start&&(obj.min=start);  
    laydate.render(obj);  
});  

//查看详细信息按钮点击事件（只有一个modal）
$("#j-parameter ").on( "click",".fileDetail",function(){
    var quickviewurl = $(this).data("quickviewurl");
    var satellitecode = $(this).data("satellitecode");
    var filenamedate = $(this).data("filenamedate");
    var type = $(this).data("title");
    if(LANGUAGE_EN){
        $("#fileTable").empty().html("<tr><td>Loading...</td></tr>");
    }else {
        $("#fileTable").empty().html("<tr><td>加载中...</td></tr>");
    }
    $("#fileTitle").text(satellitecode + " " + type + " " + filenamedate);
    if(checkGantt(satellitecode, type)){
        $("#fileText").html("<div align='center'><iframe src='//"+quickviewurl
            +"' style='width:750px;height:500px;border:0;' align='center' ></iframe>");
        $('#fileModal').modal('show');
    }else if(checkFY2TimeTable(satellitecode, type)){
        var urlFile="//"+quickviewurl;
        $("#fileTable").show();
        readUrlFile(urlFile,$("#fileText"));//读取文件内容并加入到显示modal中
        $('#fileModal').modal('show');
    }else {
        var fileUrl="//"+quickviewurl;
        $("#fileTable").show();
        readFile(fileUrl,type);
        $('#fileModal').modal('show');
    }
    
})
//查看详细信息按钮点击事件（只有一个modal）
$("#j-parameter ").on( "click",".fileGantt",function(){
    var quickviewurl=$(this).data("quickviewurl");
    var datatitle = $(this).data("title");
    var filenamedate = $(this).data("filenamedate");
    var satellitecode = $(this).data("satellitecode");
    var instrumentcode = $(this).data("instrumentcode");

    var archivename = $(this).data("archivename");
    if (instrumentcode != undefined) {
        var startTime = $("#startTime").val();
        var endTime = $("#endTime").val();
        $("#fileTitle").text(satellitecode + " " + instrumentcode + " " + datatitle + " " + filenamedate);
        $("#fileModal .modal-content").css("width","1300px").css("margin-left","-350px");
        $("#fileText").html("<div align='center'><iframe src='../operation/ttb.html?satellite="+satellitecode+"&instrument="
            +instrumentcode+"&filedate="+filenamedate+"&archivename="+archivename+"&startTime="+startTime+"&endTime="+endTime
            +"&quickviewurl="+quickviewurl+"' style='width:1250px;height:680px;border: 0;' align='center' ></iframe>");
        $("#fileTable").hide();
        $('#fileModal').modal('show');
    }
});

$('#fileModal').on('hidden.bs.modal', function () {
    // 执行一些动作...
    $("#fileModal .modal-content").css("width","1100px").css("margin-left","-25%");
    $("#fileTitle").text("");
    $("#fileText").html("");
})

//获取页面传的参数
function getQueryStringByName(name) {
    var result = location.search.match(new RegExp("[\?\&]" + name + "=([^\&]+)", "i"));
    if (result == null || result.length < 1) {
        return "";
    } else {
        return result[1];
    }
}

function readFile(fileUrl,type){
    $.ajax({
        url:fileUrl,
        type: "get",
        dataType:"text",
        success: function (data){
            var strText;
            var str;
            strText=data.valueOf().replace(/ +/g,"#");
            str=strText.replace(/\s/g,"*");
            var strnum=str.substring(0,str.length);
            var resource=new Array();
            resource=strnum.split('*');
            var option = '<tbody>';
            for (var i = 0; i < resource.length; i++) {
                if(resource[i]!=null && resource[i]!=""){
                    var entry = resource[i];
                    var arr = entry.split('#');
                    if(arr[arr.length-1]!=""){
                        arr[arr.length]="";
                    }
                    option = option + '<tr>';
                    if(type == "OneLine" || type == "1LINE"){
                        var word = "&nbsp&nbsp&nbsp&nbsp";
                        for (var j = 0; j < arr.length; j++) {
                            if(arr[j]!=null && arr[j]!=""){
                                if(i==0){
                                    word = word+arr[j]+"&nbsp;";
                                }else {
                                    if(arr[j].length>84){
                                       var str = arr[j].substring(85,arr[j].length);
                                        resource.splice(i+1,0,str);
                                       arr[j] = arr[j].substring(0,84);
                                    }
                                    option = option + '<td>' + arr[j] + '</td>';
                                }
                            }
                        }
                        if(i==0){
                            option = option + '<td>' + word + '</td></tr>';
                        }else {
                            option = option + '</tr>';
                        }
                    }else if (type == "TwoLine" || type == "2LINE" || type == "ORB"){
                        var word = "";
                        for (var j = 0; j < arr.length; j++) {
                            if(arr[j]!=null && arr[j]!=""){
                                    word = word+arr[j]+"&nbsp;&nbsp;";
                            }
                        }
                        option = option + '<td>' + word + '</td></tr>';
                    } else {
                        for (var j = 0; j < arr.length; j++) {
                            if(arr[j]!=null && arr[j]!=""){
                                option = option + '<td>' + arr[j] + '</tr>';
                            }
                        }
                        option = option + '</tr>';
                    }
                    if (i == resource.length - 1) {
                        option = option + '</tbody>';
                    }
                }
            }
            var $option = $(option);
            $("#fileTable").empty().append($option);
        },
        error: function (data){
            console.log(data);
        }
    })
}
//获取定标系数数据，并在页面中展示
function getEventData(satellitecode,satellite_series_name){
    if (!(["FY2","FY3","FY4","Other"].includes(satellite_series_name))) {
        return;
    }
    var emergencyTab = $("#emergencyTab");
    $("#emergencyTable").show();
    var payloadList = new Array();
    $.getJSON("//img.nsmc.org.cn/PORTAL/NSMC/FYCV/EVENT/" + satellite_series_name + ".json", function(data) {
        //获取定标系数类型
        for (var i = 0; i < data.length; i++){
            var satelliteList = data[i].satellite;
            for(var j = 0; j<satelliteList.length; j++){
                if(satelliteList[j] == satellitecode){
                    var payload = data[i].payload;
                    for (var k = 0; k<payload.length; k++){
                        var flag = false;
                        for (var l = 0; l<payloadList.length; l++){
                            if(payloadList[l] == payload[k]){
                                flag = true;
                            }
                        }
                        if(flag == false){
                            payloadList.push(payload[k]);
                        }
                    }
                }
            }
        }
        //添加类型按钮
        if(payloadList.length>0){
            var temp;
            if(LANGUAGE_EN){
                temp = "<div class=\"col-md-12 column\">"
                    + "<label style='margin-bottom: 1em;'>Instrument</label></div>";
            }else {
                temp = "<div class=\"col-md-12 column\"><div>"
                    + "<label style='margin-bottom: 1em;'>仪器筛选</label></div></div>";
            }
            temp += "<div class=\"column col-md-2\">"
                + "<button class=\"btn btn-block btn_blue_all emergency_all\">All</button></div>";
            for(var i = 0; i < payloadList.length; i++){
                var MonitorTingType = payloadList[i];
                temp += "<div class='column col-md-2'>"
                    + "<button class=\"btn btn-block btn_blue_each " + MonitorTingType.split(' ').join('') 
                    + "\">" + MonitorTingType + "</button></div>\n";
            }
            emergencyTab.html(temp);
            var temp1;
            for (var i = 0; i < data.length; i++){
                var satelliteList = data[i].satellite;
                for(var j = 0; j<satelliteList.length; j++){
                    if(satelliteList[j] == satellitecode){
                        if(LANGUAGE_EN){
                            temp1 = temp1 + "<tr><td>"+data[i].titleEN+"</td><td>"+data[i].categoryEN+"</td><td>"
                                +data[i].startDate+"</td><td>"+data[i].endDate+"</td><td>"+data[i].notesEN+"</td></tr>";
                        }else {
                            temp1 = temp1 + "<tr><td>"+data[i].titleCN+"</td><td>"+data[i].categoryCN+"</td><td>"
                                +data[i].startDate+"</td><td>"+data[i].endDate+"</td><td>"+data[i].notesCN+"</td></tr>";
                        }
                    }
                }
            }
            $("#emergencyTable > tbody").empty().html(temp1);
        }else {
            //展示数据
            var temp;
            for (var i = 0; i < data.length; i++){
                var satelliteList = data[i].satellite;
                for(var j = 0; j<satelliteList.length; j++){
                    if(satelliteList[j] == satellitecode){
                        if(LANGUAGE_EN){
                            temp = temp + "<tr><td>"+data[i].titleEN+"</td><td>"+data[i].categoryEN+"</td><td>"
                                +data[i].startDate+"</td><td>"+data[i].endDate+"</td><td>"+data[i].notesEN+"</td></tr>";
                        }else {
                            temp = temp + "<tr><td>"+data[i].titleCN+"</td><td>"+data[i].categoryCN+"</td><td>"
                                +data[i].startDate+"</td><td>"+data[i].endDate+"</td><td>"+data[i].notesCN+"</td></tr>";
                        }
                    }
                }
            }
            $("#emergencyTable > tbody").empty().html(temp);
        }
        //设置单个按钮点击时间，根据选择展示数据
        var allClickNum = 1;
        $("#emergencyTab > div > button.btn_blue_each").click(function(){
            $(this).toggleClass("btn_gray_each");
            $(this).toggleClass("btn_blue_each");

            var btnindex = $(this).text();
            btnindex = btnindex.split(' ').join('');
            $(".common-list-container > div."+btnindex).toggle();

            var btnGrayEach = $("#emergencyTab > div > button.btn_gray_each");

            if( btnGrayEach.length > 0) {
                $("#emergencyTab > div > button.btn_blue_all").addClass("btn_gray_all");
                $("#emergencyTab > div > button.btn_gray_all").removeClass("btn_blue_all");
                allClickNum = 2;
            }
            if( btnGrayEach.length < 1) {
                $("#emergencyTab > div > button.btn_blue_all").removeClass("btn_gray_all");
                allClickNum = 1;
            }

            var buttonList = document.getElementsByClassName("btn_blue_each");
            var checkedButtonList = new Array();
            for (var i = 0; i<buttonList.length; i++){
                if(!$(buttonList[i]).hasClass("btn_gray_each")){
                   checkedButtonList.push(buttonList[i].className);
                }
            }

            if(checkedButtonList.length == 0){
                $("#emergencyTable > tbody").empty();
            }else {
                var temp;
                for (var i = 0; i < data.length; i++){
                    var satelliteList = data[i].satellite;
                    for(var j = 0; j<satelliteList.length; j++){
                        if(satelliteList[j] == satellitecode){
                            var payloadList = data[i].payload;
                            if(payloadList.length == 0){
                                if(LANGUAGE_EN){
                                    temp = temp + "<tr><td>"+data[i].titleEN+"</td><td>"+data[i].categoryEN+"</td><td>"
                                        +data[i].startDate+"</td><td>"+data[i].endDate+"</td><td>"+data[i].notesEN+"</td></tr>";
                                }else {
                                    temp = temp + "<tr><td>"+data[i].titleCN+"</td><td>"+data[i].categoryCN+"</td><td>"
                                        +data[i].startDate+"</td><td>"+data[i].endDate+"</td><td>"+data[i].notesCN+"</td></tr>";
                                }
                            }else {
                                for(var k = 0; k < checkedButtonList.length; k++){
                                    for(var l = 0; l < payloadList.length; l++){
                                        if(checkedButtonList[k].indexOf(data[i].payload[l])>0){
                                            if(LANGUAGE_EN){
                                                temp = temp + "<tr><td>"+data[i].titleEN+"</td><td>"+data[i].categoryEN+"</td><td>"
                                                    +data[i].startDate+"</td><td>"+data[i].endDate+"</td><td>"+data[i].notesEN+"</td></tr>";
                                            }else {
                                                temp = temp + "<tr><td>"+data[i].titleCN+"</td><td>"+data[i].categoryCN+"</td><td>"
                                                    +data[i].startDate+"</td><td>"+data[i].endDate+"</td><td>"+data[i].notesCN+"</td></tr>";
                                            }
                                        }
                                    }
                                }
                            }
                        }
                    }
                }
                $("#emergencyTable > tbody").empty().html(temp);
            }
        })

        //点击all按钮
        $("#emergencyTab > div > button.btn_blue_all").click(function(){
            if(allClickNum == 1) {
                $(this).addClass("btn_gray_all"); //all按钮切换样式
                $(this).removeClass("btn_blue_all"); //all按钮切换样式
                $("#emergencyTab > div > button.btn_blue_each").addClass("btn_gray_each"); //其它按钮切换样式
                $("#emergencyTab > div > button.btn_gray_each").removeClass("btn_blue_each"); //其它按钮切换样式
                $(".common-list-container > div").hide(); //所有相关div内容切换显示
                allClickNum = 2;
            } else {
                $(this).removeClass("btn_gray_all"); //all按钮切换样式
                $(this).addClass("btn_blue_all"); //all按钮切换样式
                $("#emergencyTab > div > button.btn_gray_each").addClass("btn_blue_each"); //其它按钮切换样式
                $("#emergencyTab > div > button.btn_blue_each").removeClass("btn_gray_each"); //其它按钮切换样式
                $(".common-list-container > div").show(); //所有相关div内容切换显示
                allClickNum = 1;
            }
            //判断按钮是否包含btn_gray_all类，并展示数据
            if($(this).hasClass("btn_gray_all")){
                $("#emergencyTable > tbody").empty();
            }else {
                var temp;
                for (var i = 0; i < data.length; i++){
                    var satelliteList = data[i].satellite;
                    for(var j = 0; j<satelliteList.length; j++){
                        if(satelliteList[j] == satellitecode){
                            if(LANGUAGE_EN){
                                temp = temp + "<tr><td>"+data[i].titleEN+"</td><td>"+data[i].categoryEN+"</td><td>"
                                    +data[i].startDate+"</td><td>"+data[i].endDate+"</td><td>"+data[i].notesEN+"</td></tr>";
                            }else {
                                temp = temp + "<tr><td>"+data[i].titleCN+"</td><td>"+data[i].categoryCN+"</td><td>"
                                    +data[i].startDate+"</td><td>"+data[i].endDate+"</td><td>"+data[i].notesCN+"</td></tr>";
                            }
                        }
                    }
                }
                $("#emergencyTable > tbody").empty().html(temp);
            }
        })
    });
}
