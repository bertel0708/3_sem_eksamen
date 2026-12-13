page 50100 "BisView Setup"
{
    Caption = 'BisView opsætning';
    PageType = Card;
    SourceTable = "BisView Setup";
    UsageCategory = Administration;
    ApplicationArea = All;
    InsertAllowed = false;
    DeleteAllowed = false;

    layout
    {
        area(Content)
        {
            group(Forbindelse)
            {
                Caption = 'Forbindelse til BisView API';

                field(ApiUrl; Rec."API URL")
                {
                    ApplicationArea = All;
                    ToolTip = 'Adressen på API''et, fx https://bisview-risikoscore.azurewebsites.net (uden / til sidst).';
                }
                field(ApiKey; ApiKeyInput)
                {
                    ApplicationArea = All;
                    Caption = 'API-nøgle';
                    ExtendedDatatype = Masked;
                    ToolTip = 'Nøglen, som API''et kræver i headeren X-API-Key. Gemmes sikkert i Isolated Storage.';

                    trigger OnValidate()
                    begin
                        Rec.SetApiKey(ApiKeyInput);
                    end;
                }
            }
            group(Demo)
            {
                Caption = 'Demodata';

                field(DemoEmail; Rec."Demo e-mail")
                {
                    ApplicationArea = All;
                    ToolTip = 'Hvis udfyldt, får alle demo-leverandører denne e-mail, så I selv modtager mailen fra "Kontakt leverandør".';
                }
                field(KunDemo; Rec."Kun demo-leverandører")
                {
                    ApplicationArea = All;
                    ToolTip = 'Skjuler CRONUS'' egne leverandører på kreditorlisten, så kun BV001-BV027 vises. Slå fra for at se alle igen.';
                }
            }
        }
    }

    actions
    {
        area(Processing)
        {
            action(TestForbindelse)
            {
                ApplicationArea = All;
                Caption = 'Test forbindelse';
                Image = TestFile;
                ToolTip = 'Henter scoren for Nordisk Wavin A/S (CVR 41895128) for at teste adresse og nøgle.';

                trigger OnAction()
                var
                    BisViewClient: Codeunit "BisView Client";
                    Score: Integer;
                    Farve: Text;
                begin
                    CurrPage.SaveRecord();
                    BisViewClient.HentScore('41895128', Score, Farve);
                    Message('Forbindelsen virker. Nordisk Wavin A/S har score %1 (%2).', Score, Farve);
                end;
            }
            action(OpretDemoData)
            {
                ApplicationArea = All;
                Caption = 'Opret demodata';
                Image = CreateDocuments;
                ToolTip = 'Opretter 27 demo-leverandører (BV001-BV027) med indkøbsordrer og henter deres risikoscore.';

                trigger OnAction()
                var
                    DemoData: Codeunit "BisView Demo Data";
                begin
                    CurrPage.SaveRecord();
                    DemoData.OpretDemoData();
                end;
            }
            action(ImporterLogoer)
            {
                ApplicationArea = All;
                Caption = 'Importér logoer (zip)';
                Image = Import;
                ToolTip = 'Importerer leverandørlogoer fra en zip-fil. Hver fil skal hedde leverandørnummeret, fx BV001.png.';

                trigger OnAction()
                var
                    DemoData: Codeunit "BisView Demo Data";
                begin
                    DemoData.ImporterLogoer();
                end;
            }
            action(FjernDemoData)
            {
                ApplicationArea = All;
                Caption = 'Fjern demodata';
                Image = Delete;
                ToolTip = 'Sletter demo-leverandørerne BV001-BV027 og deres indkøbsordrer.';

                trigger OnAction()
                var
                    DemoData: Codeunit "BisView Demo Data";
                begin
                    if Confirm('Slet demo-leverandørerne BV001-BV027 og deres indkøbsordrer?') then
                        DemoData.FjernDemoData();
                end;
            }
        }
        area(Promoted)
        {
            actionref(TestForbindelse_Promoted; TestForbindelse) { }
            actionref(OpretDemoData_Promoted; OpretDemoData) { }
            actionref(ImporterLogoer_Promoted; ImporterLogoer) { }
        }
    }

    var
        ApiKeyInput: Text;

    trigger OnOpenPage()
    begin
        Rec.GetSetup();
        if Rec.HasApiKey() then
            ApiKeyInput := '********';
    end;
}
