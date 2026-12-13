tableextension 50100 "BisView Vendor" extends Vendor
{
    fields
    {
        field(50100; "BisView Score"; Integer)
        {
            Caption = 'Risikoscore';
            DataClassification = CustomerContent;
            Editable = false;
        }
        field(50101; "BisView Farve"; Text[10])
        {
            Caption = 'Risikofarve';
            DataClassification = CustomerContent;
            Editable = false;
        }
        field(50102; "BisView Opdateret"; DateTime)
        {
            Caption = 'Risiko opdateret';
            DataClassification = CustomerContent;
            Editable = false;
        }
        field(50103; "BisView Begrundelse"; Text[250])
        {
            Caption = 'Risiko begrundelse';
            DataClassification = CustomerContent;
            Editable = false;
        }
        field(50104; "BisView Status"; Enum "BisView Risk Status")
        {
            Caption = 'Risikostatus';
            DataClassification = CustomerContent;
            Editable = false;
        }
        field(50105; "BisView Svar"; Blob)
        {
            Caption = 'Svar fra BisView API';
            DataClassification = CustomerContent;
        }
        field(50106; "BisView Åbne ordrer"; Integer)
        {
            Caption = 'Åbne indkøbsordrer';
            FieldClass = FlowField;
            CalcFormula = count("Purchase Header" where("Document Type" = const(Order), "Buy-from Vendor No." = field("No.")));
            Editable = false;
        }
        field(50107; "BisView Seneste ordre"; Date)
        {
            Caption = 'Seneste ordredato';
            FieldClass = FlowField;
            CalcFormula = max("Purchase Header"."Order Date" where("Document Type" = const(Order), "Buy-from Vendor No." = field("No.")));
            Editable = false;
        }
        field(50108; "BisView Risiko"; Text[30])
        {
            Caption = 'Risiko';
            DataClassification = CustomerContent;
            Editable = false;
        }
    }

    fieldgroups
    {
        // Vises på kreditorlisten, når den står som fliser (med billeder)
        addlast(Brick; "BisView Risiko") { }
    }
}
