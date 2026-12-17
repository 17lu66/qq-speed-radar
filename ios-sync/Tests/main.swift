import Foundation
precondition(AssetParser.parse(["钻石 8,620", "点券：126850", "金币 368000", "着装度281"]) == ["鑽石":8620,"點券":126850,"金幣":368000,"著裝度":281])
precondition(AssetParser.parse(["钻石 12", "钻石 99"]).isEmpty)
precondition(AssetParser.parse(["123456", "手机号 12345678", "钻石 1.5万"]).isEmpty)
print("Parser tests passed")
