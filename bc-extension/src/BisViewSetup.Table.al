table 50100 "BisView Setup"
{
    Caption = 'BisView opsætning';
    DataClassification = CustomerContent;

    fields
    {
        field(1; "Primary Key"; Code[10])
        {
            Caption = 'Primærnøgle';
        }
        field(10; "API URL"; Text[250])
        {
            Caption = 'API-adresse';
            ExtendedDatatype = URL;
        }
        field(20; "Demo e-mail"; Text[80])
        {
            Caption = 'Demo e-mail';
            ExtendedDatatype = EMail;
        }
        field(30; "Kun demo-leverandører"; Boolean)
        {
            Caption = 'Vis kun demo-leverandører';
        }
    }

    keys
    {
        key(PK; "Primary Key") { Clustered = true; }
    }

    // API-nøglen gemmes IKKE i tabellen, men i Isolated Storage,
    // som kun denne extension kan læse.
    procedure SetApiKey(NewKey: Text)
    begin
        if NewKey = '' then begin
            if IsolatedStorage.Contains(ApiKeyName(), DataScope::Company) then
                IsolatedStorage.Delete(ApiKeyName(), DataScope::Company);
            exit;
        end;
        IsolatedStorage.Set(ApiKeyName(), NewKey, DataScope::Company);
    end;

    procedure GetApiKey(): Text
    var
        Value: Text;
    begin
        if IsolatedStorage.Get(ApiKeyName(), DataScope::Company, Value) then
            exit(Value);
        exit('');
    end;

    procedure HasApiKey(): Boolean
    begin
        exit(IsolatedStorage.Contains(ApiKeyName(), DataScope::Company));
    end;

    procedure GetSetup()
    begin
        if not Get() then begin
            Init();
            Insert();
        end;
    end;

    local procedure ApiKeyName(): Text
    begin
        exit('BisViewApiKey');
    end;
}
