# GitHub Yükleme Rehberi

Bu proje yerel olarak Git reposu haline getirilmiştir ve 10'dan fazla commit içerir. GitHub teslim linki için tek kalan adım, GitHub hesabında boş bir repo oluşturup yerel repoyu oraya göndermektir.

## 1. GitHub'da Boş Repo Oluştur

GitHub hesabına gir ve yeni repo oluştur:

```text
Repository name: network-intrusion-detection-ai
Visibility: Public veya dersin istediği şekilde Private
Initialize repository: README, .gitignore, license ekleme
```

Repo boş olmalıdır. GitHub sana aşağıdaki gibi bir URL verecek:

```text
https://github.com/KULLANICI_ADI/network-intrusion-detection-ai.git
```

## 2. Hazır Script ile Push Et

PowerShell aç:

```powershell
cd C:\Users\MEZARC1\Desktop\network-intrusion-detection-ai
.\scripts\push_to_github.ps1 -RepoUrl "https://github.com/KULLANICI_ADI/network-intrusion-detection-ai.git"
```

## 3. Manuel Komut Alternatifi

```powershell
cd C:\Users\MEZARC1\Desktop\network-intrusion-detection-ai
git branch -M main
git remote add origin https://github.com/KULLANICI_ADI/network-intrusion-detection-ai.git
git push -u origin main
```

Eğer `origin already exists` hatası alınırsa:

```powershell
git remote set-url origin https://github.com/KULLANICI_ADI/network-intrusion-detection-ai.git
git push -u origin main
```

## 4. Git Bundle Yedeği

Bu teslim klasöründe ayrıca şu dosya üretilebilir:

```text
network-intrusion-detection-ai.git.bundle
```

Bu dosya Git commit geçmişinin taşınabilir yedeğidir. GitHub erişimi geçici olarak sorun çıkarırsa repo şu şekilde geri açılabilir:

```powershell
git clone C:\Users\MEZARC1\Desktop\network-intrusion-detection-ai.git.bundle restored-project
```

## 5. Teslim Formuna Yazılacak Link

Push işleminden sonra teslim formuna GitHub repo sayfasının linkini yaz:

```text
https://github.com/KULLANICI_ADI/network-intrusion-detection-ai
```

