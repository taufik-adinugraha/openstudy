var DEPLOYED_WITH_NGINX = 0; // 0：本地启动；1：结合静态化配置启动

var DEPLOY_PLACE = ""; // 对应配置文件名中包含的分中心（例如西安分中心="xian"，东北分中心="dongbei"）

var HAS_PUBLIC_FY4A_LMI = true; // true=发布FY4A闪电产品，false=不发布

function checkPublicity() {
    if (HAS_PUBLIC_FY4A_LMI) {
        $(".j-is-optional-public").show();
    } else {
        $(".j-is-optional-public").hide();
    }
}
