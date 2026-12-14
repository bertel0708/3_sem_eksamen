codeunit 50103 "BisView Upgrade"
{
    // Udfylder feltet "Risiko" for leverandører, der fik en score i en tidligere version
    Subtype = Upgrade;

    trigger OnUpgradePerCompany()
    var
        Vendor: Record Vendor;
    begin
        Vendor.SetFilter("BisView Farve", '<>%1', '');
        if Vendor.FindSet(true) then
            repeat
                Vendor."BisView Status" := Vendor."BisView Status"::Vurderet;
                case LowerCase(Vendor."BisView Farve") of
                    'grøn':
                        Vendor."BisView Risiko" := 'Lav risiko';
                    'gul':
                        Vendor."BisView Risiko" := 'Middel risiko';
                    'rød':
                        Vendor."BisView Risiko" := 'Høj risiko';
                end;
                Vendor."BisView Risiko" := CopyStr(Vendor."BisView Risiko" + ' · ' + Format(Vendor."BisView Score") + '/20', 1, MaxStrLen(Vendor."BisView Risiko"));
                Vendor.Modify();
            until Vendor.Next() = 0;
    end;
}
